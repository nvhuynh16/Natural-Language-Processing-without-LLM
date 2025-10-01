"""
Debug PaddleOCR to understand the correct API usage
"""

import os
import sys
import pytesseract
from pdf2image import convert_from_path

# Configure paths
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['PATH'] = r'C:\Users\darks\AppData\Local\Programs\MiKTeX\miktex\bin\x64' + os.pathsep + os.environ.get('PATH', '')

print("=" * 80)
print("PADDLEOCR DEBUG - Understanding the API")
print("=" * 80)
print()

# Convert first page only for testing
print("Converting first page to image...")
pages = convert_from_path('tests/753-95.pdf', dpi=200, first_page=1, last_page=1)
test_image = 'test_page.png'
pages[0].save(test_image)
print(f"Saved test image: {test_image}")
print()

# Import PaddleOCR
print("Importing PaddleOCR...")
from paddleocr import PaddleOCR
print("Imported successfully")
print()

# Initialize with different configurations
print("Initializing PaddleOCR...")
print("-" * 80)

try:
    # Try basic initialization
    ocr = PaddleOCR(lang='en')
    print("[SUCCESS] PaddleOCR initialized with lang='en'")
    print()

    # Check what methods are available
    print("Available methods:")
    methods = [method for method in dir(ocr) if not method.startswith('_')]
    for method in methods:
        print(f"  - {method}")
    print()

    # Try predict method
    print("Test 1: Using .predict() method")
    print("-" * 80)
    result = ocr.predict(test_image)
    print(f"Result type: {type(result)}")
    print(f"Result keys: {result.keys() if isinstance(result, dict) else 'Not a dict'}")
    print()

    if isinstance(result, dict):
        for key, value in result.items():
            print(f"  {key}: {type(value)}")
            if isinstance(value, (list, tuple)) and len(value) > 0:
                print(f"    Length: {len(value)}")
                print(f"    First item type: {type(value[0])}")
                if len(value) > 0:
                    print(f"    First item: {value[0]}")
            elif isinstance(value, str):
                print(f"    Value: {value[:200]}")
    print()

    # Try to extract text from result
    print("Test 2: Extracting text from result")
    print("-" * 80)

    if isinstance(result, dict):
        # Try different possible keys
        possible_keys = ['rec_text', 'text', 'texts', 'ocr_text', 'result']

        for key in possible_keys:
            if key in result:
                print(f"Found key: {key}")
                data = result[key]
                print(f"  Type: {type(data)}")
                print(f"  Content: {data}")

                if isinstance(data, list) and len(data) > 0:
                    print(f"  First few items: {data[:3]}")
                    # Try to concatenate
                    try:
                        text = " ".join(str(item) for item in data)
                        print(f"  Combined text length: {len(text)}")
                        print(f"  First 200 chars: {text[:200]}")
                    except:
                        print("  Could not combine items")
                print()

    # Try ocr() method if it exists
    print("Test 3: Checking for .ocr() method")
    print("-" * 80)
    if hasattr(ocr, 'ocr'):
        print("Found .ocr() method, trying it...")
        try:
            # Try without any extra parameters
            result2 = ocr.ocr(test_image)
            print(f"Result type: {type(result2)}")
            print(f"Result: {result2}")
            print()
        except Exception as e:
            print(f"Error calling .ocr(): {e}")
            print()

    # Print full result structure for debugging
    print("Test 4: Full result structure")
    print("-" * 80)
    import json
    try:
        # Try to pretty print the result
        if isinstance(result, dict):
            for key, value in result.items():
                print(f"\n{key}:")
                if isinstance(value, (list, tuple)):
                    print(f"  List with {len(value)} items")
                    if len(value) > 0 and len(value) <= 5:
                        for i, item in enumerate(value):
                            print(f"    [{i}]: {item}")
                    elif len(value) > 5:
                        print(f"    First 3 items:")
                        for i in range(3):
                            print(f"    [{i}]: {value[i]}")
                        print(f"    ... ({len(value) - 3} more items)")
                elif isinstance(value, str):
                    if len(value) < 500:
                        print(f"  {value}")
                    else:
                        print(f"  {value[:500]}... (truncated)")
                else:
                    print(f"  {value}")
    except Exception as e:
        print(f"Error printing result: {e}")

except Exception as e:
    print(f"[FAILED] Error: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 80)
print("Debug complete")
print("=" * 80)

# Cleanup
if os.path.exists(test_image):
    os.remove(test_image)