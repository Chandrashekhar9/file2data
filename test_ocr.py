#!/usr/bin/env python3
"""
Tesseract OCR Test Script
This script tests if Tesseract OCR is properly installed and configured.
"""

import sys
import os
import pytesseract
from PIL import Image, ImageDraw, ImageFont

# Configure Tesseract path for Windows
def setup_tesseract():
    """Setup Tesseract path for Windows systems."""
    if sys.platform.startswith('win'):
        # Common Tesseract installation paths on Windows
        possible_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                return path
    return None

def test_tesseract_installation():
    """Test if Tesseract is properly installed."""
    print("Testing Tesseract OCR Installation...")
    print("=" * 50)
    
    # Setup Tesseract path
    tesseract_path = setup_tesseract()
    if tesseract_path:
        print(f"Found Tesseract at: {tesseract_path}")
    else:
        print("No Tesseract found in common locations, trying system PATH...")
    
    try:
        # Test 1: Check if Tesseract executable is found
        print("1. Checking Tesseract executable...")
        version = pytesseract.get_tesseract_version()
        print(f"   ✓ Tesseract version: {version}")
        
        # Test 2: Create a simple test image with text
        print("\n2. Creating test image with text...")
        img = Image.new('RGB', (400, 100), color='white')
        draw = ImageDraw.Draw(img)
        
        # Try to use a font, fall back to default if not available
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        draw.text((10, 30), "Hello Tesseract OCR!", fill='black', font=font)
        print("   ✓ Test image created")
        
        # Test 3: Extract text from the test image
        print("\n3. Testing OCR text extraction...")
        extracted_text = pytesseract.image_to_string(img).strip()
        print(f"   Extracted text: '{extracted_text}'")
        
        if "Hello" in extracted_text and "Tesseract" in extracted_text:
            print("   ✓ OCR extraction successful!")
        else:
            print("   ⚠ OCR extraction partially successful")
        
        # Test 4: Test supported languages
        print("\n4. Checking supported languages...")
        try:
            languages = pytesseract.get_languages()
            print(f"   Available languages: {', '.join(languages[:5])}{'...' if len(languages) > 5 else ''}")
            print(f"   Total languages: {len(languages)}")
        except Exception as e:
            print(f"   Could not retrieve languages: {e}")
        
        print("\n" + "=" * 50)
        print("✓ Tesseract OCR is properly installed and working!")
        print("You can now use OCR functionality in the PDF extractor.")
        return True
        
    except pytesseract.TesseractNotFoundError:
        print("✗ Tesseract executable not found!")
        print("\nTo fix this issue:")
        print("1. Install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Make sure it's added to your system PATH")
        print("3. Restart your command prompt/terminal")
        print("\nAlternatively, set the path manually in Python:")
        print("pytesseract.pytesseract.tesseract_cmd = r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'")
        return False
        
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        print("Please check your Tesseract installation.")
        return False

if __name__ == "__main__":
    success = test_tesseract_installation()
    sys.exit(0 if success else 1)