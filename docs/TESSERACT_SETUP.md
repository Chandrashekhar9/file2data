# Tesseract OCR Setup Guide for Windows

This guide will help you set up Tesseract OCR to enable text extraction from image-based PDFs.

## Method 1: Complete OCR Setup (Tesseract + Poppler)

### Step 1: Download and Install Tesseract
1. Go to: https://github.com/UB-Mannheim/tesseract/wiki
2. Download the Windows installer (tesseract-ocr-w64-setup-v5.x.x.exe)
3. Run the installer as Administrator
4. Install to default location: `C:\Program Files\Tesseract-OCR\`
5. Make sure to check "Add to PATH" during installation

### Step 2: Install Poppler (Required for PDF to Image Conversion)
1. Go to: https://github.com/oschwartz10612/poppler-windows/releases/
2. Download the latest poppler Windows release (poppler-xx.xx.x_x64.7z)
3. Extract to a folder (e.g., `C:\poppler`)
4. Add `C:\poppler\Library\bin` to your system PATH:
   - Open System Properties → Environment Variables
   - Edit the PATH variable
   - Add the new path: `C:\poppler\Library\bin`
   - Click OK and restart your command prompt

### Step 3: Verify Installation
Open Command Prompt and run:
```cmd
tesseract --version
pdftoppm -h
```

Both commands should show version/help information.

### Step 4: Test OCR Setup
```bash
python test_ocr.py
```

### Step 5: Test with Your Extractor
```bash
python extractor.py input.pdf pdf_output.csv pdf_output.db
```

## Method 2: Using Chocolatey (Alternative)

If you have Chocolatey installed:
```cmd
choco install tesseract
```

## Method 3: Manual PATH Setup (If needed)

If Tesseract is installed but not in PATH:

1. Add to System PATH:
   - Open System Properties → Environment Variables
   - Add to PATH: `C:\Program Files\Tesseract-OCR`
   - Restart Command Prompt

2. Or set in Python (temporary fix):
```python
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

## Troubleshooting

### Error: "tesseract is not recognized"
- Tesseract is not in PATH
- Restart Command Prompt/PowerShell after installation
- Check if Tesseract is installed in the correct directory

### Error: "TesseractNotFoundError"
- Make sure Tesseract executable is accessible
- Try the manual PATH setup method above

### Slow OCR Processing
- OCR is computationally intensive
- Large PDFs may take several minutes
- Consider processing specific pages only

## Testing OCR

Create a test script to verify OCR works:

```python
import pytesseract
from PIL import Image

# Test with a simple image
try:
    # This should work if Tesseract is properly installed
    version = pytesseract.get_tesseract_version()
    print(f"Tesseract version: {version}")
    print("OCR is ready!")
except:
    print("OCR setup issue - check installation")
```

## Performance Tips

1. **For better OCR results:**
   - Ensure good image quality
   - High contrast between text and background
   - Minimal skew in the image

2. **For faster processing:**
   - Use specific page ranges instead of 'all'
   - Consider preprocessing images (deskew, denoise)

## Language Support

Tesseract supports multiple languages. To install additional languages:
1. Download language packs from the same GitHub page
2. Place them in: `C:\Program Files\Tesseract-OCR\tessdata\`
3. Use with: `pytesseract.image_to_string(image, lang='fra')` (for French)

## After Installation

Once Tesseract is installed, your extractor will automatically:
1. Try table extraction first (fastest)
2. Try text extraction second (fast)
3. Fall back to OCR third (slower but works on images)

The extractor will show "Running OCR fallback (this may be slow)..." when using OCR.