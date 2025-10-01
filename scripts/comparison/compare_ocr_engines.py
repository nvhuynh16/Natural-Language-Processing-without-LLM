"""
Quick Comparison: Tesseract vs PaddleOCR vs EasyOCR
Test on first 3 pages of 753-95.pdf
"""

import os
import time
import pytesseract
from pdf2image import convert_from_path

# Configure paths
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['PATH'] = r'C:\Users\darks\AppData\Local\Programs\MiKTeX\miktex\bin\x64' + os.pathsep + os.environ.get('PATH', '')

print("\n" + "=" * 80)
print("OCR ENGINE COMPARISON - First 3 Pages")
print("=" * 80)
print()

# Convert 3 pages
print("Converting first 3 pages to images...")
pages = convert_from_path('tests/753-95.pdf', dpi=200, first_page=1, last_page=3)
print(f"Converted {len(pages)} pages\n")

# Save as temporary files
temp_files = []
for i, page_image in enumerate(pages, 1):
    temp_file = f'temp_compare_{i}.png'
    page_image.save(temp_file)
    temp_files.append(temp_file)

results = {}

# Test 1: Tesseract
print("1. Testing Tesseract...")
print("-" * 80)
start = time.time()
tesseract_text = ""
for i, temp_file in enumerate(temp_files, 1):
    print(f"  Processing page {i}/3...")
    text = pytesseract.image_to_string(temp_file)
    tesseract_text += text
elapsed = time.time() - start
results['Tesseract'] = {
    'time': elapsed,
    'chars': len(tesseract_text),
    'words': len(tesseract_text.split())
}
print(f"  [SUCCESS] Complete: {elapsed:.1f}s ({elapsed/3:.1f}s/page)")
print()

# Test 2: PaddleOCR
print("2. Testing PaddleOCR...")
print("-" * 80)
try:
    from paddleocr import PaddleOCR
    import warnings
    warnings.filterwarnings('ignore')

    ocr = PaddleOCR(lang='en')

    start = time.time()
    paddle_text = ""
    for i, temp_file in enumerate(temp_files, 1):
        print(f"  Processing page {i}/3...")
        result = ocr.predict(temp_file)
        if result and 'rec_text' in result:
            for text in result['rec_text']:
                paddle_text += text + " "
    elapsed = time.time() - start
    results['PaddleOCR'] = {
        'time': elapsed,
        'chars': len(paddle_text),
        'words': len(paddle_text.split())
    }
    print(f"  [SUCCESS] Complete: {elapsed:.1f}s ({elapsed/3:.1f}s/page)")
except ImportError:
    print("  [FAILED] Not installed (pip install paddleocr paddlepaddle)")
    results['PaddleOCR'] = None
print()

# Test 3: EasyOCR
print("3. Testing EasyOCR...")
print("-" * 80)
try:
    import easyocr

    reader = easyocr.Reader(['en'], verbose=False)

    start = time.time()
    easy_text = ""
    for i, temp_file in enumerate(temp_files, 1):
        print(f"  Processing page {i}/3...")
        result = reader.readtext(temp_file, detail=0)
        easy_text += " ".join(result)
    elapsed = time.time() - start
    results['EasyOCR'] = {
        'time': elapsed,
        'chars': len(easy_text),
        'words': len(easy_text.split())
    }
    print(f"  [SUCCESS] Complete: {elapsed:.1f}s ({elapsed/3:.1f}s/page)")
except ImportError:
    print("  [FAILED] Not installed (pip install easyocr)")
    results['EasyOCR'] = None
print()

# Cleanup
for temp_file in temp_files:
    os.remove(temp_file)

# Results summary
print("=" * 80)
print("COMPARISON RESULTS (3 pages)")
print("=" * 80)
print()

print(f"{'Engine':<15} {'Time':<12} {'Per Page':<12} {'Characters':<15} {'Words':<10}")
print("-" * 80)

baseline_time = results['Tesseract']['time']

for engine, data in results.items():
    if data:
        time_val = data['time']
        per_page = time_val / 3
        chars = data['chars']
        words = data['words']
        comparison = f"({time_val/baseline_time:.1f}x)" if engine != 'Tesseract' else "(baseline)"

        print(f"{engine:<15} {time_val:>6.1f}s {comparison:<12} {per_page:>6.1f}s     {chars:>10,}     {words:>10,}")
    else:
        print(f"{engine:<15} Not installed")

print()
print("=" * 80)
print("RECOMMENDATIONS")
print("=" * 80)

if results.get('PaddleOCR'):
    paddle_time = results['PaddleOCR']['time']
    if paddle_time < baseline_time:
        improvement = ((baseline_time - paddle_time) / baseline_time) * 100
        print(f"\n[+] PaddleOCR is {improvement:.0f}% faster than Tesseract")
        print("  Recommendation: Use PaddleOCR for faster processing")
    else:
        print(f"\n[+] Tesseract performed better on this test")

if results.get('EasyOCR'):
    easy_time = results['EasyOCR']['time']
    if easy_time > baseline_time * 2:
        print(f"\n[+] EasyOCR is slower but may have better accuracy")
        print("  Recommendation: Use EasyOCR when accuracy is critical")

print("\nFor full 87-page document:")
for engine, data in results.items():
    if data:
        projected = (data['time'] / 3) * 87
        print(f"  {engine}: ~{projected:.0f}s ({projected/60:.1f} minutes)")

print()