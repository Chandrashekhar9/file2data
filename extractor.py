import sys
import os
import glob
import pandas as pd
import pdfplumber
import camelot
from pdf2image import convert_from_path
import pytesseract
from sqlalchemy import create_engine
import warnings

# Suppress cryptography deprecation warning
warnings.filterwarnings("ignore", category=DeprecationWarning, module="pypdf.*")

# Configure Tesseract path for Windows
def setup_tesseract():
    """Setup Tesseract path for Windows systems."""
    if sys.platform.startswith('win'):
        # Common Tesseract installation paths on Windows
        possible_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe',
            # Add more paths if needed
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                return path
    return None

def setup_poppler():
    """Setup Poppler path for Windows systems."""
    if sys.platform.startswith('win'):
        # Common Poppler installation paths on Windows
        possible_paths = [
            r'C:\poppler\Library\bin',
            r'C:\Program Files\poppler\bin',
            r'C:\Program Files (x86)\poppler\bin',
            r'C:\poppler\bin',
        ]
        
        for path in possible_paths:
            pdftoppm_path = os.path.join(path, 'pdftoppm.exe')
            if os.path.exists(pdftoppm_path):
                # Add poppler to PATH for this session
                current_path = os.environ.get('PATH', '')
                if path not in current_path:
                    os.environ['PATH'] = path + os.pathsep + current_path
                return path
    return None

# Setup Tesseract and Poppler paths on import
tesseract_path = setup_tesseract()
poppler_path = setup_poppler()

def extract_from_pdf_tables(path):
    try:
        print("Attempting table extraction with Camelot...")
        # Try Camelot for structured tables
        tables = camelot.read_pdf(path, pages='all', flavor='lattice')  # tried lattice first
        if tables and len(tables) > 0:
            print(f"Found {len(tables)} tables using lattice method")
            dfs = [t.df for t in tables]
            return pd.concat(dfs, ignore_index=True)
        
        # fallback to stream flavor
        print("Lattice method found no tables, trying stream method...")
        tables = camelot.read_pdf(path, pages='all', flavor='stream')
        if tables and len(tables) > 0:
            print(f"Found {len(tables)} tables using stream method")
            dfs = [t.df for t in tables]
            return pd.concat(dfs, ignore_index=True)
        
        print("No tables found with either method")
    except Exception as e:
        print("Camelot error:", e)
    return None

def extract_text_pdf(path):
    texts = []
    try:
        with pdfplumber.open(path) as pdf:
            print(f"PDF Analysis: {len(pdf.pages)} pages detected")
            text_pages = 0
            
            for i, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                if text.strip():
                    text_pages += 1
                texts.append(text)
            
            print(f"Text found on {text_pages}/{len(pdf.pages)} pages")
            
            if text_pages == 0:
                print("No text content found - PDF appears to be image-based")
                return ""
                
        return "\n\n".join(texts)
    except Exception as e:
        print("pdfplumber error:", e)
        return ""

def ocr_pdf(path, lang='auto'):
    # Convert pages to images and OCR them
    try:
        # Check if tesseract is available
        version = pytesseract.get_tesseract_version()
        print(f"Using Tesseract OCR v{version}")
        if tesseract_path:
            print(f"Tesseract path: {tesseract_path}")
        
        # Check if poppler is available
        if poppler_path:
            print(f"Poppler path: {poppler_path}")
        else:
            print("Poppler not found in common locations, trying system PATH...")
        
        # Get available languages
        available_languages = pytesseract.get_languages()
        
        # Determine OCR language
        if lang == 'auto':
            # For Indian documents, try Hindi + English combination
            if 'hin' in available_languages:
                ocr_lang = 'hin+eng'  # Hindi + English
                print("Auto-detected: Using Hindi + English OCR")
            else:
                ocr_lang = 'eng'
                print("Hindi not available, using English OCR")
        else:
            ocr_lang = lang
            print(f"Using specified language: {ocr_lang}")
            
        print("Running OCR fallback (this may be slow)...")
        images = convert_from_path(path)
        text_pages = []
        for i, im in enumerate(images):
            print(f"Processing page {i+1}/{len(images)} with {ocr_lang}...")
            # Use the specified language for OCR
            text = pytesseract.image_to_string(im, lang=ocr_lang)
            text_pages.append(text)
        return "\n\n".join(text_pages)
    except pytesseract.TesseractNotFoundError:
        print("Warning: Tesseract OCR not found or not accessible.")
        if tesseract_path:
            print(f"Configured path: {tesseract_path}")
            print("Path exists but pytesseract can't access it.")
        else:
            print("No valid Tesseract installation found in common locations.")
        print("Install Tesseract OCR or add it to PATH.")
        print("Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        return ""
    except Exception as e:
        error_msg = str(e)
        if "poppler" in error_msg.lower():
            print("OCR Error: Poppler is required for PDF to image conversion.")
            if poppler_path:
                print(f"Poppler found at: {poppler_path}")
                print("But pdf2image still can't access it. Try:")
                print("1. Restart your command prompt/terminal")
                print("2. Or add C:\\poppler\\Library\\bin to your system PATH permanently")
            else:
                print("To fix this:")
                print("1. Download poppler for Windows from: https://github.com/oschwartz10612/poppler-windows/releases/")
                print("2. Extract to a folder (e.g., C:\\poppler)")
                print("3. Add C:\\poppler\\Library\\bin to your system PATH")
                print("4. Restart your command prompt and try again")
        else:
            print(f"OCR error: {error_msg}")
        return ""

def extract_from_excel(path):
    try:
        # read all sheets and concat
        xls = pd.read_excel(path, sheet_name=None)
        dfs = []
        for name, df in xls.items():
            if not df.empty:
                df['__sheet__'] = name
                dfs.append(df)
        
        if dfs:
            return pd.concat(dfs, ignore_index=True)
        else:
            print("No data found in any sheets.")
            return None
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None

def process_folder(input_folder, output_base_folder='output', ocr_language='auto'):
    """Process all supported files in a folder and organize outputs."""
    print(f"🔍 Processing folder: {input_folder}")
    
    # Create base output folder if it doesn't exist
    os.makedirs(output_base_folder, exist_ok=True)
    
    # Get folder name for organization
    folder_name = os.path.basename(input_folder.rstrip('/\\'))
    if not folder_name:
        folder_name = "batch_processing"
    
    # Create timestamped output folder
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_folder = os.path.join(output_base_folder, f"{folder_name}_{timestamp}")
    os.makedirs(output_folder, exist_ok=True)
    
    print(f"📁 Output folder: {output_folder}")
    
    # Find all supported files
    supported_extensions = ['*.pdf', '*.PDF', '*.xls', '*.XLS', '*.xlsx', '*.XLSX']
    files_to_process = []
    
    for ext in supported_extensions:
        pattern = os.path.join(input_folder, ext)
        files_to_process.extend(glob.glob(pattern))
        # Also check subdirectories
        pattern_recursive = os.path.join(input_folder, '**', ext)
        files_to_process.extend(glob.glob(pattern_recursive, recursive=True))
    
    # Remove duplicates
    files_to_process = list(set(files_to_process))
    
    if not files_to_process:
        print("❌ No supported files found in the folder.")
        print("   Supported formats: PDF, Excel (.xls, .xlsx)")
        return False
    
    print(f"📋 Found {len(files_to_process)} files to process:")
    for file_path in files_to_process:
        rel_path = os.path.relpath(file_path, input_folder)
        print(f"   • {rel_path}")
    
    # Process each file
    results = {"success": [], "failed": []}
    
    for i, file_path in enumerate(files_to_process, 1):
        print(f"\n🔄 Processing {i}/{len(files_to_process)}: {os.path.basename(file_path)}")
        
        # Generate output file names
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # Clean filename for output (remove special characters)
        safe_name = "".join(c for c in base_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_name = safe_name.replace(' ', '_')
        
        out_csv = os.path.join(output_folder, f"{safe_name}.csv")
        out_db = os.path.join(output_folder, f"{safe_name}.db")
        
        # Process the file
        try:
            success = main(file_path, out_csv, out_db, ocr_language)
            if success:
                results["success"].append(file_path)
                print(f"   ✅ Success: {os.path.basename(file_path)}")
            else:
                results["failed"].append(file_path)
                print(f"   ❌ Failed: {os.path.basename(file_path)}")
        except Exception as e:
            results["failed"].append(file_path)
            print(f"   ❌ Error processing {os.path.basename(file_path)}: {str(e)}")
    
    # Generate summary
    print(f"\n📊 Processing Summary:")
    print(f"   ✅ Successful: {len(results['success'])}")
    print(f"   ❌ Failed: {len(results['failed'])}")
    print(f"   📁 Output folder: {output_folder}")
    
    if results['failed']:
        print(f"\n❌ Failed files:")
        for failed_file in results['failed']:
            print(f"   • {os.path.basename(failed_file)}")
    
    # Create summary report
    summary_file = os.path.join(output_folder, "processing_summary.txt")
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write(f"Batch Processing Summary\n")
        f.write(f"="*50 + "\n")
        f.write(f"Input folder: {input_folder}\n")
        f.write(f"Output folder: {output_folder}\n")
        f.write(f"Processing time: {timestamp}\n")
        f.write(f"OCR Language: {ocr_language}\n\n")
        
        f.write(f"Total files found: {len(files_to_process)}\n")
        f.write(f"Successfully processed: {len(results['success'])}\n")
        f.write(f"Failed to process: {len(results['failed'])}\n\n")
        
        if results['success']:
            f.write("Successful files:\n")
            for success_file in results['success']:
                f.write(f"  ✅ {os.path.basename(success_file)}\n")
            f.write("\n")
        
        if results['failed']:
            f.write("Failed files:\n")
            for failed_file in results['failed']:
                f.write(f"  ❌ {os.path.basename(failed_file)}\n")
    
    print(f"📋 Summary report saved: {summary_file}")
    return len(results['success']) > 0

def main(input_path, out_csv, out_db_path, ocr_language='auto'):
    # Validate input file exists
    if not os.path.exists(input_path):
        print(f"Error: Input file '{input_path}' does not exist.")
        return False
    
    # Get file extension
    _, ext = os.path.splitext(input_path.lower())
    
    # Create output directories if they don't exist
    csv_dir = os.path.dirname(out_csv)
    db_dir = os.path.dirname(out_db_path)
    
    if csv_dir:  # Only create directory if dirname is not empty
        os.makedirs(csv_dir, exist_ok=True)
    if db_dir:  # Only create directory if dirname is not empty
        os.makedirs(db_dir, exist_ok=True)
    
    # Setup database connection
    out_db_uri = f"sqlite:///{out_db_path}"
    try:
        engine = create_engine(out_db_uri)
    except Exception as e:
        print(f"Error creating database connection: {e}")
        return False

    if ext in ('.xls', '.xlsx'):
        try:
            df = extract_from_excel(input_path)
            if df is not None and not df.empty:
                df.to_csv(out_csv, index=False)
                df.to_sql('extracted_data', engine, if_exists='replace', index=False)
                print(f"Excel -> CSV ({out_csv}) and SQLite ({out_db_path}) done.")
                print(f"Extracted {len(df)} rows of data.")
                return True
            else:
                print("No data found in Excel file.")
                return False
        except Exception as e:
            print(f"Error processing Excel file: {e}")
            return False

    if ext == '.pdf':
        # 1) try table extraction
        df = extract_from_pdf_tables(input_path)
        if df is not None and not df.empty:
            try:
                df.to_csv(out_csv, index=False)
                df.to_sql('extracted_data', engine, if_exists='replace', index=False)
                print(f"Tables extracted from PDF -> CSV ({out_csv}) and SQLite ({out_db_path}).")
                print(f"Extracted {len(df)} rows of data.")
                return True
            except Exception as e:
                print(f"Error saving table data: {e}")

        # 2) try text extraction
        text = extract_text_pdf(input_path)
        if text and text.strip():
            try:
                # simple approach: save raw text as one-column CSV
                df_text = pd.DataFrame({'text': text.splitlines()})
                # Remove empty lines
                df_text = df_text[df_text['text'].str.strip() != '']
                if not df_text.empty:
                    df_text.to_csv(out_csv, index=False)
                    df_text.to_sql('extracted_text', engine, if_exists='replace', index=False)
                    print(f"PDF text extracted -> CSV ({out_csv}) and SQLite ({out_db_path}).")
                    print(f"Extracted {len(df_text)} lines of text.")
                    return True
            except Exception as e:
                print(f"Error saving text data: {e}")

        # 3) OCR fallback - use specified language
        text = ocr_pdf(input_path, lang=ocr_language)
        if text and text.strip():
            try:
                df_text = pd.DataFrame({'text': text.splitlines()})
                # Remove empty lines
                df_text = df_text[df_text['text'].str.strip() != '']
                if not df_text.empty:
                    df_text.to_csv(out_csv, index=False)
                    df_text.to_sql('extracted_text', engine, if_exists='replace', index=False)
                    print(f"PDF OCR extraction -> CSV ({out_csv}) and SQLite ({out_db_path}).")
                    print(f"Extracted {len(df_text)} lines of text.")
                    return True
            except Exception as e:
                print(f"Error saving OCR data: {e}")

    if ext not in ['.pdf', '.xls', '.xlsx']:
        print(f"Unsupported file type '{ext}'. Supported formats: .pdf, .xls, .xlsx")
    else:
        print("No data could be extracted from the file. Possible reasons:")
        print("- PDF contains only images (install Tesseract for OCR)")
        print("- File is corrupted or password protected")
        print("- File contains no readable text or tables")
    return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("file2data - Document Data Extractor v2.0")
        print("=" * 50)
        print()
        print("SINGLE FILE MODE:")
        print("  python extractor.py <input-file> <output.csv> <output.db> [--lang=LANG]")
        print()
        print("FOLDER BATCH MODE:")
        print("  python extractor.py <input-folder> [--lang=LANG]")
        print("  (Creates organized output folder automatically)")
        print()
        print("Examples:")
        print("  # Single file")
        print("  python extractor.py document.pdf output/data.csv output/data.db")
        print("  python extractor.py document.pdf output/data.csv output/data.db --lang=hin+eng")
        print()
        print("  # Process entire folder")
        print("  python extractor.py input/documents/")
        print("  python extractor.py /path/to/pdf/folder --lang=hin+eng")
        print()
        print("Supported formats: PDF, Excel (.xls, .xlsx)")
        print("Output formats: CSV and SQLite database")
        print()
        print("OCR Language options:")
        print("  --lang=auto     : Auto-detect (Hindi+English for Indian content)")
        print("  --lang=hin+eng  : Hindi + English (recommended for Indian docs)")
        print("  --lang=hin      : Hindi only")
        print("  --lang=eng      : English only")
        sys.exit(1)
    
    # Check if first argument is a folder
    input_path = sys.argv[1]
    
    if os.path.isdir(input_path):
        # FOLDER MODE - Batch processing
        print("🔄 Batch Processing Mode")
        
        # Parse optional language parameter
        ocr_lang = 'auto'
        for arg in sys.argv[2:]:
            if arg.startswith('--lang='):
                ocr_lang = arg.split('=')[1]
                break
        
        print(f"📁 Input folder: {input_path}")
        print(f"🌐 OCR Language: {ocr_lang}")
        
        success = process_folder(input_path, ocr_language=ocr_lang)
        
        if success:
            print("\n🎉 Batch processing completed!")
            sys.exit(0)
        else:
            print("\n❌ Batch processing failed or no files processed.")
            sys.exit(1)
    
    else:
        # SINGLE FILE MODE - Original functionality
        if len(sys.argv) < 4:
            print("❌ Single file mode requires output paths.")
            print("Usage: python extractor.py <input-file> <output.csv> <output.db> [--lang=LANG]")
            print()
            print("Or use folder mode: python extractor.py <input-folder> [--lang=LANG]")
            sys.exit(1)
    
        input_file = sys.argv[1]
        output_csv = sys.argv[2]
        output_db = sys.argv[3]
        
        # Parse optional language parameter
        ocr_lang = 'auto'
        if len(sys.argv) > 4 and sys.argv[4].startswith('--lang='):
            ocr_lang = sys.argv[4].split('=')[1]
        
        print(f"📄 Single File Processing Mode")
        print(f"📂 Input file: {input_file}")
        print(f"📋 Output CSV: {output_csv}")
        print(f"🗄️  Output DB: {output_db}")
        print(f"🌐 OCR Language: {ocr_lang}")
        print("-" * 50)
        
        success = main(input_file, output_csv, output_db, ocr_lang)
        
        if success:
            print("-" * 50)
            print("✅ Extraction completed successfully!")
            sys.exit(0)
        else:
            print("-" * 50)
            print("❌ Extraction failed. Check the error messages above.")
            sys.exit(1)
