"""
Test PaddleOCR on first 5 pages of 753-95.pdf
Compare performance with Tesseract
"""

import os
import time
import pytesseract

# Configure paths
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['PATH'] = r'C:\Users\darks\AppData\Local\Programs\MiKTeX\miktex\bin\x64' + os.pathsep + os.environ.get('PATH', '')

print("=" * 80)
print("PADDLEOCR TEST - First 5 Pages")
print("=" * 80)
print()

# Check if PaddleOCR is installed
try:
    from paddleocr import PaddleOCR
    print("✓ PaddleOCR is installed")
except ImportError:
    print("✗ PaddleOCR not found")
    print("\nInstall with: pip install paddleocr paddlepaddle")
    exit(1)

from pdf2image import convert_from_path

print("✓ Dependencies loaded")
print()

# Initialize PaddleOCR
print("Initializing PaddleOCR...")
ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
print("✓ PaddleOCR ready")
print()

# Convert first 5 pages
print("Converting first 5 pages to images...")
pages = convert_from_path('tests/753-95.pdf', dpi=200, first_page=1, last_page=5)
print(f"✓ Converted {len(pages)} pages")
print()

# Process pages
print("Processing with PaddleOCR...")
print("-" * 80)

all_text = ""
start_time = time.time()

for i, page_image in enumerate(pages, 1):
    page_start = time.time()

    # Save temporary image
    temp_file = f'temp_page_{i}.png'
    page_image.save(temp_file)

    # Extract text using PaddleOCR
    result = ocr.ocr(temp_file, cls=True)

    # Combine text from all detected regions
    page_text = ""
    if result and result[0]:
        for line in result[0]:
            page_text += line[1][0] + " "

    all_text += f"\n--- Page {i} ---\n{page_text}\n"

    # Clean up
    os.remove(temp_file)

    page_elapsed = time.time() - page_start
    print(f"  Page {i}: {page_elapsed:.2f}s - {len(page_text)} characters")

elapsed = time.time() - start_time

print()
print("=" * 80)
print("RESULTS")
print("=" * 80)
print(f"Total time: {elapsed:.1f}s")
print(f"Average per page: {elapsed/5:.1f}s")
print(f"Total characters: {len(all_text):,}")
print(f"Total words: {len(all_text.split()):,}")
print()

print("Comparison with Tesseract (from previous run):")
print(f"  Tesseract (5 pages): ~12s (2.4s per page)")
print(f"  PaddleOCR (5 pages): {elapsed:.1f}s ({elapsed/5:.1f}s per page)")
print()

if elapsed < 12:
    improvement = ((12 - elapsed) / 12) * 100
    print(f"  PaddleOCR is {improvement:.0f}% faster! ⭐")
else:
    print(f"  PaddleOCR is {elapsed/12:.1f}x slower")

print()
print("First 500 characters extracted:")
print("-" * 80)
print(all_text[:500])
print("...")
print()

# Save results
output_file = 'paddleocr_test_results.txt'
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(all_text)
print(f"Full text saved to: {output_file}")