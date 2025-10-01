"""
Test PaddleOCR with correct API usage (FIXED)
"""

import os
import time
import pytesseract
from pdf2image import convert_from_path

# Configure paths
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['PATH'] = r'C:\Users\darks\AppData\Local\Programs\MiKTeX\miktex\bin\x64' + os.pathsep + os.environ.get('PATH', '')

print("=" * 80)
print("PADDLEOCR TEST - FIXED API (First 3 Pages)")
print("=" * 80)
print()

# Initialize PaddleOCR
print("Initializing PaddleOCR...")
from paddleocr import PaddleOCR
ocr = PaddleOCR(lang='en')
print("Initialized")
print()

# Convert first 3 pages
print("Converting first 3 pages to images...")
pages = convert_from_path('tests/753-95.pdf', dpi=200, first_page=1, last_page=3)
print(f"Converted {len(pages)} pages")
print()

# Process with PaddleOCR
print("Processing with PaddleOCR...")
print("-" * 80)

start_time = time.time()
all_text = ""

for i, page_image in enumerate(pages, 1):
    page_start = time.time()

    # Save temporary image
    temp_file = f'temp_paddle_{i}.png'
    page_image.save(temp_file)

    # Run OCR - using .predict() method
    result = ocr.predict(temp_file)

    # Extract text - result is a list with one dict per page
    page_text = ""
    if result and len(result) > 0:
        page_result = result[0]  # Get first (and only) page result
        if 'rec_texts' in page_result:
            # rec_texts is a list of strings
            texts = page_result['rec_texts']
            page_text = " ".join(texts)

    all_text += page_text + "\n"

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
print(f"Average per page: {elapsed/3:.1f}s")
print(f"Total characters: {len(all_text):,}")
print(f"Total words: {len(all_text.split()):,}")
print()

print("First 500 characters extracted:")
print("-" * 80)
print(all_text[:500])
print("...")
print()

# Compare with previous Tesseract result
print("Comparison with Tesseract (from previous run):")
print(f"  Tesseract (3 pages): ~2.6s (0.9s per page), 3,032 chars")
print(f"  PaddleOCR (3 pages): {elapsed:.1f}s ({elapsed/3:.1f}s per page), {len(all_text):,} chars")
print()

if len(all_text) > 1000:
    print("[SUCCESS] PaddleOCR is now extracting text correctly!")
else:
    print("[WARNING] Less text extracted than expected")

# Save results
output_file = 'paddleocr_fixed_test_results.txt'
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(all_text)
print(f"\nFull text saved to: {output_file}")