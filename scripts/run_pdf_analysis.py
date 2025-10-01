"""
Run PDF Analysis with OCR - Configure paths and execute analysis
"""

import os
import sys
import pytesseract

# Configure Tesseract path for Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Configure poppler path for pdf2image (via MiKTeX)
os.environ['PATH'] = r'C:\Users\darks\AppData\Local\Programs\MiKTeX\miktex\bin\x64' + os.pathsep + os.environ.get('PATH', '')

print("=" * 80)
print("OCR Configuration")
print("=" * 80)
print(f"Tesseract: {pytesseract.pytesseract.tesseract_cmd}")
print(f"Tesseract Version: {pytesseract.get_tesseract_version()}")
print(f"Poppler: MiKTeX pdftoppm")
print()

# Import and run the analysis
from analyze_pdf_with_ocr import main

if __name__ == "__main__":
    main()