#!/usr/bin/env python3
"""
Comprehensive Test Script for PDF/Excel Data Extractor
Tests all functionality including Excel, PDF tables, PDF text, and OCR capabilities.
"""

import os
import sys
import subprocess
import pandas as pd
from datetime import datetime

def run_extractor(input_file, output_csv, output_db):
    """Run the extractor and return success status."""
    cmd = [
        sys.executable, 
        "extractor.py", 
        input_file, 
        output_csv, 
        output_db
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Process timed out after 5 minutes"
    except Exception as e:
        return False, "", str(e)

def check_output_files(csv_file, db_file):
    """Check if output files exist and contain data."""
    csv_exists = os.path.exists(csv_file) and os.path.getsize(csv_file) > 0
    db_exists = os.path.exists(db_file) and os.path.getsize(db_file) > 0
    
    rows_csv = 0
    rows_db = 0
    
    if csv_exists:
        try:
            df = pd.read_csv(csv_file)
            rows_csv = len(df)
        except:
            pass
    
    if db_exists:
        try:
            import sqlite3
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            if tables:
                table_name = tables[0][0]
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                rows_db = cursor.fetchone()[0]
            conn.close()
        except:
            pass
    
    return csv_exists, db_exists, rows_csv, rows_db

def main():
    """Run comprehensive tests."""
    print("PDF/Excel Data Extractor - Comprehensive Test Suite")
    print("=" * 60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Test configurations
    tests = [
        {
            'name': 'Excel Multi-Sheet Extraction',
            'input': 'test_data.xlsx',
            'csv_out': 'test_excel_output.csv',
            'db_out': 'test_excel_output.db',
            'description': 'Tests Excel file with multiple sheets'
        },
        {
            'name': 'PDF Table Extraction',
            'input': 'sample_with_table.pdf',
            'csv_out': 'test_pdf_table_output.csv', 
            'db_out': 'test_pdf_table_output.db',
            'description': 'Tests text-based PDF with structured tables'
        },
        {
            'name': 'Image-based PDF (OCR)',
            'input': 'input.pdf',
            'csv_out': 'test_pdf_ocr_output.csv',
            'db_out': 'test_pdf_ocr_output.db',
            'description': 'Tests image-based PDF requiring OCR'
        }
    ]
    
    results = []
    
    for i, test in enumerate(tests, 1):
        print(f"Test {i}/{len(tests)}: {test['name']}")
        print(f"Description: {test['description']}")
        print(f"Input file: {test['input']}")
        
        # Check if input file exists
        if not os.path.exists(test['input']):
            print(f"❌ SKIP - Input file '{test['input']}' not found")
            results.append({'test': test['name'], 'status': 'SKIPPED', 'reason': 'Input file not found'})
            print()
            continue
        
        # Run the extraction
        print("Running extraction...")
        success, stdout, stderr = run_extractor(
            test['input'], 
            test['csv_out'], 
            test['db_out']
        )
        
        if success:
            # Check output files
            csv_ok, db_ok, csv_rows, db_rows = check_output_files(test['csv_out'], test['db_out'])
            
            if csv_ok and db_ok and csv_rows > 0:
                print(f"✅ SUCCESS - Extracted {csv_rows} rows")
                results.append({'test': test['name'], 'status': 'SUCCESS', 'rows': csv_rows})
            else:
                print(f"⚠️  PARTIAL - Files created but may be empty (CSV: {csv_rows} rows)")
                results.append({'test': test['name'], 'status': 'PARTIAL', 'rows': csv_rows})
        else:
            if "Tesseract OCR not found" in stdout:
                print("⚠️  OCR NOT AVAILABLE - Install Tesseract for image-based PDF support")
                results.append({'test': test['name'], 'status': 'OCR_MISSING', 'reason': 'Tesseract not installed'})
            else:
                print("❌ FAILED")
                if stdout:
                    print(f"Output: {stdout[:200]}...")
                if stderr:
                    print(f"Error: {stderr[:200]}...")
                results.append({'test': test['name'], 'status': 'FAILED', 'reason': stderr[:100] if stderr else 'Unknown error'})
        
        print()
    
    # Print summary
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for result in results:
        status = result['status']
        test_name = result['test']
        
        if status == 'SUCCESS':
            print(f"✅ {test_name}: {result['rows']} rows extracted")
        elif status == 'PARTIAL':
            print(f"⚠️  {test_name}: Partially successful ({result.get('rows', 0)} rows)")
        elif status == 'OCR_MISSING':
            print(f"⚠️  {test_name}: OCR not available (install Tesseract)")
        elif status == 'SKIPPED':
            print(f"⏭️  {test_name}: Skipped - {result['reason']}")
        else:
            print(f"❌ {test_name}: Failed - {result.get('reason', 'Unknown error')}")
    
    print()
    
    # Overall assessment
    success_count = sum(1 for r in results if r['status'] == 'SUCCESS')
    total_runnable = sum(1 for r in results if r['status'] != 'SKIPPED')
    
    if success_count == len(tests):
        print("🎉 ALL TESTS PASSED - Extractor is fully functional!")
    elif success_count > 0:
        print(f"✅ PARTIALLY WORKING - {success_count}/{total_runnable} tests passed")
        if any(r['status'] == 'OCR_MISSING' for r in results):
            print("💡 Install Tesseract OCR for complete PDF support")
    else:
        print("❌ ISSUES DETECTED - Please check the errors above")
    
    print()
    print("📋 For OCR setup instructions, see: TESSERACT_SETUP.md")
    print("📋 For usage help, see: README.md")

if __name__ == "__main__":
    main()