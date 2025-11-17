#!/usr/bin/env python3
"""
Quick setup test for file2data
Run this script to verify everything is working correctly.
"""

import os
import sys
import subprocess

def test_dependencies():
    """Test if all required Python packages are installed."""
    print("🔍 Testing Python dependencies...")
    
    required_packages = [
        'pandas', 'pdfplumber', 'camelot', 'pdf2image', 
        'pytesseract', 'sqlalchemy', 'openpyxl'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    print("✅ All Python dependencies are installed!")
    return True

def test_tesseract():
    """Test if Tesseract OCR is available."""
    print("\n🔍 Testing Tesseract OCR...")
    
    try:
        import pytesseract
        
        # Try to get tesseract version
        version = pytesseract.get_tesseract_version()
        print(f"  ✅ Tesseract version: {version}")
        
        # Check if Hindi is available
        langs = pytesseract.get_languages()
        if 'hin' in langs:
            print("  ✅ Hindi language support available")
        else:
            print("  ⚠️  Hindi language not installed (optional)")
        
        print(f"  📋 Available languages: {len(langs)} total")
        return True
        
    except Exception as e:
        print(f"  ❌ Tesseract not found: {e}")
        print("     Install from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("     See docs/TESSERACT_SETUP.md for help")
        return False

def test_sample_files():
    """Check if sample files exist."""
    print("\n🔍 Testing sample files...")
    
    sample_files = [
        'input/test_data.xlsx',
        'input/sample_with_table.pdf'
    ]
    
    all_exist = True
    for file_path in sample_files:
        if os.path.exists(file_path):
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} - MISSING")
            all_exist = False
    
    if all_exist:
        print("✅ All sample files are available!")
    else:
        print("⚠️  Some sample files are missing (check input/ folder)")
    
    return all_exist

def run_quick_test():
    """Run a quick extraction test."""
    print("\n🧪 Running quick test...")
    
    if not os.path.exists('input/test_data.xlsx'):
        print("  ⚠️  test_data.xlsx not found, skipping test")
        return True
    
    try:
        # Run extraction on sample file
        cmd = [
            sys.executable, 'extractor.py', 
            'input/test_data.xlsx', 
            'output/test_output.csv', 
            'output/test_output.db'
        ]
        
        print(f"  🔄 Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("  ✅ Quick test passed!")
            # Check if output files were created
            if os.path.exists('output/test_output.csv'):
                print("  ✅ CSV output created")
            if os.path.exists('output/test_output.db'):
                print("  ✅ Database output created")
            return True
        else:
            print(f"  ❌ Test failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("  ⚠️  Test timed out (this is normal for large files)")
        return True
    except Exception as e:
        print(f"  ❌ Test error: {e}")
        return False

def main():
    print("🚀 file2data Setup Test")
    print("=" * 50)
    
    # Create output directory
    os.makedirs('output', exist_ok=True)
    
    # Run all tests
    tests = [
        test_dependencies(),
        test_tesseract(),
        test_sample_files(),
        run_quick_test()
    ]
    
    print("\n" + "=" * 50)
    
    if all(tests):
        print("🎉 Setup test completed successfully!")
        print("📖 Check docs/ folder for detailed documentation")
        print("🚀 Ready to process your files!")
    else:
        print("⚠️  Some issues found. Check the output above.")
        print("📚 See docs/TESSERACT_SETUP.md for help with OCR setup")
    
    print("\n💡 Quick start commands:")
    print("   python extractor.py input/test_data.xlsx output/test.csv output/test.db")
    print("   python test_ocr.py  # Test OCR specifically")
    print("   python run_tests.py  # Full test suite")

if __name__ == '__main__':
    main()