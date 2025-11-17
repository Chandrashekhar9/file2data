# 📄 file2data

[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![OCR Support](https://img.shields.io/badge/OCR-Hindi%20%7C%20120%2B%20Languages-orange.svg)](README.md)

A comprehensive Python-based tool for extracting data from PDF files and Excel spreadsheets, with advanced OCR support for multilingual documents including Hindi. Export extracted data to CSV and SQLite database formats.

> **Perfect for:** Government documents, voter lists, financial reports, research papers, and any document processing workflow requiring multilingual support.

## 📋 Table of Contents
- [Features](#-features)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [Documentation](#-documentation)
- [Contributing](#contributing)
- [License](#license)

## 🚀 Quick Start

```bash
# Clone and setup
git clone https://github.com/your-username/file2data.git
cd file2data
python -m venv env
env\Scripts\activate  # Windows
pip install -r requirements.txt

# Verify setup (recommended)
python setup_test.py

# Test with sample files
python extractor.py input/test_data.xlsx output/sample.csv output/sample.db
python extractor.py input/sample_with_table.pdf output/pdf_test.csv output/pdf_test.db --lang=hin+eng
```

## ✨ Features

### 📊 **Multi-Format Support**
- **PDF Processing**: 
  - Smart table extraction using Camelot (lattice & stream methods)
  - Text extraction using pdfplumber
  - Advanced OCR with pytesseract (supports 120+ languages)
  - **Hindi Language Support** with Devanagari script recognition
- **Excel Processing**: 
  - Multi-sheet support with automatic consolidation
  - Data validation and error handling
- **Output Formats**: 
  - CSV files for data analysis and Excel compatibility
  - SQLite database for structured queries and applications

### 🚀 **Processing Modes**
- **Single File**: Process individual documents with custom output paths
- **Batch Processing**: Process entire folders with automatic organization
- **Timestamped Output**: Each batch creates organized, timestamped output folders
- **Progress Tracking**: Real-time processing status and summary reports

### 🌐 **Language Support**
- **Hindi OCR**: Full Devanagari script support for Indian documents
- **Multilingual**: Support for 120+ languages via Tesseract
- **Mixed Language**: Process documents with multiple languages simultaneously
- **Auto Detection**: Intelligent language detection for optimal results

## 🔧 Installation

### Prerequisites
- Python 3.11+ installed
- Git (for cloning the repository)

### Quick Setup
1. **Clone the repository**
```bash
git clone https://github.com/your-username/file2data.git
cd file2data
```

2. **Create virtual environment**
```bash
python -m venv env
# Windows
env\Scripts\activate
# Linux/Mac
source env/bin/activate
```

3. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

4. **Install OCR Components** (Required for image-based PDFs and Hindi support)
   
   **Windows:**
   - Download Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
   - Download Poppler: https://github.com/oschwartz10612/poppler-windows/releases/
   - See `TESSERACT_SETUP.md` for detailed instructions
   
   **Linux (Ubuntu/Debian):**
   ```bash
   sudo apt-get install tesseract-ocr tesseract-ocr-hin poppler-utils
   ```
   
   **macOS:**
   ```bash
   brew install tesseract tesseract-lang poppler
   ```

### Verify Installation
```bash
python test_ocr.py  # Test OCR setup
python run_tests.py # Run complete test suite
```

## 🚀 Usage

### Basic Usage
```bash
python extractor.py <input-file> <output.csv> <output.db>
```

### Language-Specific Extraction
```bash
# For Hindi documents (recommended for Indian documents)
python extractor.py document.pdf output.csv output.db --lang=hin+eng

# For Hindi only
python extractor.py document.pdf output.csv output.db --lang=hin

# For English only
python extractor.py document.pdf output.csv output.db --lang=eng

# Auto-detection (default)
python extractor.py document.pdf output.csv output.db --lang=auto
```

### Examples

```bash
# Single file processing
python extractor.py input/hindi_document.pdf output/voter_data.csv output/voter_data.db --lang=hin+eng
python extractor.py input/spreadsheet.xlsx output/data.csv output/data.db
python extractor.py input/report.pdf output/tables.csv output/tables.db

# Batch processing (NEW!) - Process entire folders
python extractor.py input/documents/ --lang=hin+eng
python extractor.py /path/to/pdf/folder --lang=auto
python batch_process.py input/government_docs/ --lang=hin+eng
```

## 📁 Project Structure

```
file2data/
├── 📄 extractor.py          # Main extraction script (single file + batch mode)
├── 📄 batch_process.py      # Dedicated batch processing wrapper
├── 📄 setup_test.py         # Setup verification & testing
├── 📋 requirements.txt      # Python dependencies
├── 🧪 test_ocr.py          # OCR setup verification
├── 🔬 run_tests.py         # Complete test suite
├── 📂 input/               # Sample input files
│   ├── test_data.xlsx      # Excel sample
│   ├── sample_with_table.pdf
│   └── input.pdf           # Hindi sample
├── 📂 output/              # Generated output files
│   ├── .gitkeep           # Preserves folder structure
│   └── batch_YYYYMMDD_HHMMSS/  # Auto-created timestamped folders
│       ├── file1.csv      # Individual file outputs
│       ├── file1.db
│       └── processing_summary.txt  # Batch processing report
├── 📂 docs/                # Detailed documentation
│   ├── TESSERACT_SETUP.md  # OCR installation guide
│   ├── HINDI_OCR_REPORT.md # Hindi OCR capabilities
│   ├── USAGE_EXAMPLES.md   # Usage patterns & examples
│   └── FINAL_STATUS.md     # Development summary
└── 📂 env/                 # Virtual environment (auto-created)
```

## Supported File Types

- **PDF Files**: `.pdf`
- **Excel Files**: `.xls`, `.xlsx`

## Output

The tool creates two output files:

1. **CSV File**: Contains the extracted data in comma-separated format
2. **SQLite Database**: Contains the same data in a structured database with table names:
   - `extracted_data` - for structured data (tables, Excel sheets)
   - `extracted_text` - for plain text data from PDFs

## How It Works

### PDF Processing
1. **Table Extraction**: Tries to extract structured tables using Camelot (lattice method first, then stream method)
2. **Text Extraction**: Falls back to text extraction using pdfplumber
3. **OCR Processing**: As a last resort, converts PDF to images and uses OCR (requires Tesseract)

### Excel Processing
- Reads all sheets from the Excel file
- Adds a `__sheet__` column to identify the source sheet
- Combines all sheets into a single dataset

## Error Handling

The tool includes comprehensive error handling for:
- Missing input files
- Unsupported file formats
- Database connection issues
- Missing OCR dependencies
- Empty or corrupted files

## Dependencies

- `pandas` - Data manipulation
- `pdfplumber` - PDF text extraction
- `camelot-py` - PDF table extraction
- `pdf2image` - PDF to image conversion
- `pytesseract` - OCR processing
- `sqlalchemy` - Database operations
- `openpyxl` - Excel file processing

## Notes

- Large PDF files may take significant time to process, especially with OCR
- OCR functionality requires Tesseract to be installed separately
- The tool automatically detects the best extraction method for each file type
- Multiple sheets in Excel files are combined with a sheet identifier column

## Testing

### Test OCR Installation
Run the included test script to check if Tesseract OCR is properly installed:
```bash
python test_ocr.py
```

### Test with Sample Files
The repository includes sample files for testing:
- `test_data.xlsx` - Excel file with multiple sheets
- `sample_with_table.pdf` - Text-based PDF with tables (created during testing)

```bash
# Test Excel extraction
python extractor.py test_data.xlsx excel_test.csv excel_test.db

# Test PDF table extraction  
python extractor.py sample_with_table.pdf pdf_test.csv pdf_test.db

# Test image-based PDF (requires Tesseract)
python extractor.py input.pdf image_pdf_test.csv image_pdf_test.db
```

## Troubleshooting

### Common Issues

1. **"Tesseract not found" error**: 
   - Install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki
   - See `TESSERACT_SETUP.md` for detailed installation instructions
   - Run `python test_ocr.py` to verify installation

2. **"No data could be extracted" message**:
   - For PDFs: File may be image-based (install Tesseract for OCR)
   - For Excel: Check if file is corrupted or password-protected
   - Verify file format is supported (.pdf, .xls, .xlsx)

3. **Empty output**: Check if the input file contains extractable data
4. **Database errors**: Ensure you have write permissions in the output directory
5. **Memory issues**: Large files may require more system memory

### PDF-Specific Issues

- **Image-based PDFs**: Require Tesseract OCR for text extraction
- **Scanned documents**: OCR extraction may be slower and less accurate
- **Complex layouts**: Table extraction works best with well-structured tables
- **Password-protected PDFs**: Not currently supported

### Performance Tips

- **Text-based PDFs**: Extract fastest (tables > text > OCR)
- **Large files**: Process specific pages if possible
- **OCR processing**: Can take several minutes for large image-based PDFs

### Warnings

- The cryptography deprecation warning can be safely ignored
- OCR is a fallback method and may not be 100% accurate
- Always verify extracted data for critical applications

## 📚 Documentation

For detailed information, check the `docs/` folder:

- **[Tesseract Setup Guide](docs/TESSERACT_SETUP.md)** - Complete OCR installation instructions
- **[Hindi OCR Report](docs/HINDI_OCR_REPORT.md)** - Hindi language capabilities and results
- **[Development Status](docs/FINAL_STATUS.md)** - Project completion summary

### Quick Help

**Common Issues:**
- `Tesseract not found` → Install Tesseract OCR (see docs/TESSERACT_SETUP.md)
- `No data extracted` → Try OCR with `--lang=hin+eng` for Hindi documents
- `Empty output` → Check if file is password-protected or corrupted

**Language Codes:**
- `--lang=hin` (Hindi only)
- `--lang=eng` (English only)  
- `--lang=hin+eng` (Hindi + English, recommended)
- `--lang=auto` (Auto-detect, default)

**Batch Processing Output:**
- Creates timestamped folders: `output/foldername_20251117_141814/`
- Individual CSV and DB files for each processed document
- Processing summary report with success/failure details
- Preserves original filenames (sanitized for safe file system usage)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup
```bash
# Clone and setup
git clone https://github.com/your-username/file2data.git
cd file2data
python -m venv env
source env/bin/activate  # or env\Scripts\activate on Windows
pip install -r requirements.txt

# Run tests
python run_tests.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) for optical character recognition
- [Camelot](https://camelot-py.readthedocs.io/) for PDF table extraction
- [pdfplumber](https://github.com/jsvine/pdfplumber) for PDF text extraction
- The Python community for excellent libraries and documentation

---

**Made with ❤️ for document processing workflows**