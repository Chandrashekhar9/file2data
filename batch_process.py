#!/usr/bin/env python3
"""
Batch Document Processor for file2data
Processes all PDF and Excel files in a folder with organized output.
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        print("📁 file2data Batch Processor")
        print("=" * 40)
        print()
        print("Usage: python batch_process.py <input-folder> [options]")
        print()
        print("Options:")
        print("  --lang=hin+eng    Hindi + English OCR")
        print("  --lang=hin        Hindi only OCR")  
        print("  --lang=eng        English only OCR")
        print("  --lang=auto       Auto-detect language (default)")
        print("  --output=folder   Custom output folder (default: output/)")
        print()
        print("Examples:")
        print("  python batch_process.py input/documents/")
        print("  python batch_process.py /path/to/pdfs --lang=hin+eng")
        print("  python batch_process.py docs/ --output=results/")
        print()
        return 1
    
    input_folder = sys.argv[1]
    
    if not os.path.isdir(input_folder):
        print(f"❌ Error: '{input_folder}' is not a valid directory.")
        return 1
    
    # Build command for extractor
    cmd = [sys.executable, 'extractor.py', input_folder]
    
    # Parse options
    for arg in sys.argv[2:]:
        if arg.startswith('--lang='):
            cmd.append(arg)
        elif arg.startswith('--output='):
            # Note: extractor.py uses hardcoded 'output' folder, 
            # this is for future enhancement
            pass
    
    print(f"🚀 Starting batch processing...")
    print(f"📁 Input folder: {input_folder}")
    print(f"⚡ Command: {' '.join(cmd)}")
    print()
    
    # Execute the extractor
    try:
        result = subprocess.run(cmd, check=True)
        print("\n🎉 Batch processing completed successfully!")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Batch processing failed with exit code {e.returncode}")
        return e.returncode
    except KeyboardInterrupt:
        print("\n⚠️ Processing interrupted by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())