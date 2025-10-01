"""
Demo: OCR Features
Shows how to use OCR to extract text from images and PDFs
"""

from src.document_reader import DocumentReader
from src.ocr_config import list_ocr_backends
from pathlib import Path


def main():
    print("=" * 80)
    print("NLP Document Processing - OCR Demo")
    print("=" * 80)
    print()

    # Show available OCR backends
    print("Available OCR Backends:")
    print("-" * 80)
    list_ocr_backends()

    # Check what formats are supported
    print("\n" + "=" * 80)
    print("Supported File Formats:")
    print("=" * 80)
    formats = DocumentReader.get_supported_formats()
    for category, extensions in formats.items():
        print(f"{category.capitalize()}: {', '.join(extensions)}")

    print("\n" + "=" * 80)
    print("OCR Usage Examples:")
    print("=" * 80)

    # Example 1: Using default Tesseract
    print("\n1. Using Tesseract OCR (Default):")
    print("   reader = DocumentReader()")
    print("   text = reader.read('document.png')")
    print()
    print("   # Tesseract is the most widely used OCR engine")
    print("   # Requires: pip install pytesseract Pillow")
    print("   # System: Install tesseract-ocr package")

    # Example 2: Using EasyOCR
    print("\n2. Using EasyOCR (High Accuracy):")
    print("   reader = DocumentReader(ocr_backend='easyocr')")
    print("   text = reader.read('scanned_document.jpg')")
    print()
    print("   # EasyOCR uses deep learning for high accuracy")
    print("   # Requires: pip install easyocr")
    print("   # Best for: Complex layouts, handwriting")

    # Example 3: Using TrOCR
    print("\n3. Using TrOCR (Transformer-based):")
    print("   reader = DocumentReader(ocr_backend='trocr')")
    print("   text = reader.read('printed_text.png')")
    print()
    print("   # TrOCR uses transformer models")
    print("   # Requires: pip install transformers torch Pillow")
    print("   # Best for: High-quality printed text")

    # Example 4: Using PaddleOCR
    print("\n4. Using PaddleOCR (Fast & Accurate):")
    print("   reader = DocumentReader(ocr_backend='paddleocr')")
    print("   text = reader.read('multilingual_doc.png')")
    print()
    print("   # PaddleOCR offers good speed/accuracy balance")
    print("   # Requires: pip install paddleocr paddlepaddle")
    print("   # Best for: Production systems")

    # Example 5: Reading PDFs
    print("\n5. Reading PDF Documents:")
    print("   # Text-based PDF (no OCR needed):")
    print("   reader = DocumentReader()")
    print("   text = reader.read('document.pdf')")
    print()
    print("   # Scanned PDF (automatic OCR fallback):")
    print("   text = reader.read('scanned.pdf')")
    print("   # Automatically uses OCR if no text found")

    # Example 6: Multi-language support
    print("\n6. Multi-language OCR:")
    print("   # Spanish:")
    print("   reader = DocumentReader(ocr_backend='tesseract', ocr_language='spa')")
    print()
    print("   # French:")
    print("   reader = DocumentReader(ocr_backend='tesseract', ocr_language='fra')")
    print()
    print("   # German:")
    print("   reader = DocumentReader(ocr_backend='tesseract', ocr_language='deu')")
    print()
    print("   # Chinese Simplified:")
    print("   reader = DocumentReader(ocr_backend='tesseract', ocr_language='chi_sim')")

    # Example 7: Getting OCR confidence
    print("\n7. Checking OCR Quality:")
    print("   reader = DocumentReader(ocr_backend='tesseract')")
    print("   text = reader.read('image.png')")
    print("   metadata = reader.get_metadata()")
    print("   if 'ocr_confidence' in metadata:")
    print("       print(f\"Confidence: {metadata['ocr_confidence']:.2%}\")")

    # Example 8: OCR info
    print("\n8. Getting OCR Information:")
    print("   reader = DocumentReader(ocr_backend='easyocr')")
    print("   reader.read('image.png')  # Use OCR once")
    print("   info = reader.get_ocr_info()")
    print("   print(info['backend'])    # 'EasyOCR'")
    print("   print(info['accuracy'])   # 'high'")
    print("   print(info['speed'])      # 'slow'")

    # Real-world workflow
    print("\n" + "=" * 80)
    print("Real-World Workflow:")
    print("=" * 80)
    print("""
    # 1. Create reader with preferred OCR backend
    reader = DocumentReader(ocr_backend='tesseract', ocr_language='eng')

    # 2. Read various document types
    text1 = reader.read('contract.pdf')         # PDF
    text2 = reader.read('receipt.jpg')          # Image
    text3 = reader.read('report.txt')           # Text file

    # 3. Process extracted text with NLP
    from src.summarizer import Summarizer
    from src.table_extractor import TableExtractor

    summarizer = Summarizer()
    summary = summarizer.summarize(text1, method='extractive')

    extractor = TableExtractor()
    tables = extractor.extract_tables(text1)

    # 4. Export results
    for i, table in enumerate(tables):
        extractor.export_to_csv(table, f'output_table_{i}.csv')
    """)

    # Installation tips
    print("\n" + "=" * 80)
    print("Installation Guide:")
    print("=" * 80)
    print("""
    # Basic OCR (Tesseract):
    pip install pytesseract Pillow pdfplumber pdf2image

    # System dependencies:
    # Ubuntu/Debian:
    sudo apt-get install tesseract-ocr poppler-utils

    # macOS:
    brew install tesseract poppler

    # Windows:
    # 1. Install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
    # 2. Install Poppler: http://blog.alivate.com.au/poppler-windows/

    # Advanced OCR (EasyOCR):
    pip install easyocr

    # Fast OCR (PaddleOCR):
    pip install paddleocr paddlepaddle

    # All OCR backends:
    pip install -r requirements-ocr.txt
    """)

    # Troubleshooting
    print("\n" + "=" * 80)
    print("Troubleshooting:")
    print("=" * 80)
    print("""
    # ImportError for pytesseract:
    - Install: pip install pytesseract
    - Install system package: tesseract-ocr

    # TesseractNotFoundError:
    - Add Tesseract to system PATH
    - Or set path: pytesseract.pytesseract.tesseract_cmd = r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'

    # Poor OCR accuracy:
    - Use higher resolution images (300 DPI recommended)
    - Ensure good contrast and lighting
    - Try different OCR backends (EasyOCR, PaddleOCR)
    - Specify correct language

    # Slow performance:
    - Use Tesseract or PaddleOCR (faster than EasyOCR)
    - Process smaller image regions
    - Use GPU acceleration if available
    """)

    print("\n" + "=" * 80)
    print("Demo Complete!")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Install OCR dependencies: pip install -r requirements-ocr.txt")
    print("2. Try reading your own images/PDFs")
    print("3. Compare different OCR backends for your use case")
    print("4. Integrate with NLP features (summarization, search, tables)")


if __name__ == "__main__":
    main()