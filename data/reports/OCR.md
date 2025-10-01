# OCR Documentation

Complete guide to using OCR (Optical Character Recognition) in the NLP Document Processing System.

## Overview

The system supports **4 different OCR backends** for extracting text from images and scanned PDFs:
- **Tesseract** (default) - Industry standard, reliable
- **EasyOCR** - Deep learning based, very accurate
- **TrOCR** - Transformer-based, state-of-the-art
- **PaddleOCR** - Fast and accurate, production-ready

## Installation

### Basic Setup (Tesseract - Recommended)

#### Python Packages
```bash
pip install pytesseract Pillow pdfplumber pdf2image
```

#### System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr poppler-utils
```

**macOS:**
```bash
brew install tesseract poppler
```

**Windows:**
1. Download Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
2. Download Poppler: http://blog.alivate.com.au/poppler-windows/
3. Add both to system PATH

### Advanced OCR Backends

**EasyOCR:**
```bash
pip install easyocr opencv-python
```

**PaddleOCR:**
```bash
pip install paddleocr paddlepaddle
# Or for GPU support:
pip install paddleocr paddlepaddle-gpu
```

**TrOCR:**
```bash
# Already included if you have transformers installed
pip install transformers torch Pillow
```

**Install All:**
```bash
pip install -r requirements-ocr.txt
```

## Usage

### Basic Image OCR

```python
from src.document_reader import DocumentReader

# Default Tesseract
reader = DocumentReader()
text = reader.read('receipt.jpg')
print(text)
```

### Choosing OCR Backend

```python
# Tesseract (default - balanced)
reader = DocumentReader(ocr_backend='tesseract')

# EasyOCR (high accuracy)
reader = DocumentReader(ocr_backend='easyocr')

# TrOCR (transformer-based)
reader = DocumentReader(ocr_backend='trocr')

# PaddleOCR (fast)
reader = DocumentReader(ocr_backend='paddleocr')
```

### Multi-language Support

```python
# Spanish
reader = DocumentReader(ocr_backend='tesseract', ocr_language='spa')
text = reader.read('documento_espanol.png')

# French
reader = DocumentReader(ocr_language='fra')

# German
reader = DocumentReader(ocr_language='deu')

# Chinese Simplified
reader = DocumentReader(ocr_language='chi_sim')

# Arabic
reader = DocumentReader(ocr_language='ara')
```

### Reading PDFs

```python
reader = DocumentReader()

# Text-based PDF (no OCR needed)
text = reader.read('document.pdf')

# Scanned PDF (automatically uses OCR if needed)
text = reader.read('scanned_contract.pdf')
```

### Checking OCR Quality

```python
reader = DocumentReader(ocr_backend='tesseract')
text = reader.read('invoice.png')

# Get OCR confidence score
metadata = reader.get_metadata()
if 'ocr_confidence' in metadata:
    confidence = metadata['ocr_confidence']
    print(f"OCR Confidence: {confidence:.1%}")

    if confidence < 0.7:
        print("Warning: Low confidence, consider using different backend or improving image quality")
```

### Getting OCR Information

```python
reader = DocumentReader(ocr_backend='easyocr')
reader.read('document.jpg')

# Get OCR backend info
info = reader.get_ocr_info()
print(f"Backend: {info['backend']}")
print(f"Accuracy: {info['accuracy']}")
print(f"Speed: {info['speed']}")
print(f"Language: {info['language']}")
```

## Backend Comparison

### Tesseract
**Best for:** General purpose OCR
- ✅ Pros: Reliable, fast, 100+ languages, widely supported
- ❌ Cons: May struggle with handwriting or complex layouts
- **Use when:** You need a reliable default with good language support

### EasyOCR
**Best for:** Complex layouts, handwritten text
- ✅ Pros: Very accurate, handles difficult cases well, 80+ languages
- ❌ Cons: Slower, requires more memory
- **Use when:** Accuracy is more important than speed

### TrOCR
**Best for:** High-quality printed text
- ✅ Pros: State-of-the-art accuracy for printed text
- ❌ Cons: Slow, primarily English/Latin scripts
- **Use when:** Processing high-quality scans of printed documents

### PaddleOCR
**Best for:** Production systems
- ✅ Pros: Fast, accurate, good balance, 80+ languages
- ❌ Cons: Larger model size
- **Use when:** Building production systems with high throughput

## Performance Tips

### Image Quality
```python
# For best OCR results:
# 1. Use 300 DPI or higher
# 2. Ensure good contrast (black text on white background)
# 3. Avoid skewed or rotated images
# 4. Remove noise/artifacts
# 5. Use appropriate image format (PNG for documents)
```

### Pre-processing
```python
from PIL import Image, ImageEnhance

# Enhance image before OCR
image = Image.open('document.jpg')

# Increase contrast
enhancer = ImageEnhance.Contrast(image)
image = enhancer.enhance(2.0)

# Convert to grayscale
image = image.convert('L')

# Save and process
image.save('enhanced.png')
reader = DocumentReader()
text = reader.read('enhanced.png')
```

### Batch Processing
```python
from pathlib import Path

reader = DocumentReader(ocr_backend='paddleocr')  # Fastest backend

image_files = Path('documents/').glob('*.png')
results = {}

for img_path in image_files:
    try:
        text = reader.read(img_path)
        results[img_path.name] = text
        print(f"Processed: {img_path.name}")
    except Exception as e:
        print(f"Error processing {img_path.name}: {e}")
```

## Troubleshooting

### TesseractNotFoundError
**Problem:** Tesseract executable not found

**Solutions:**
```python
# Option 1: Add to PATH
# Windows: Add C:\Program Files\Tesseract-OCR to PATH
# Linux/Mac: Should work after apt-get/brew install

# Option 2: Set path explicitly
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Poor OCR Accuracy
**Problem:** Text extraction is inaccurate

**Solutions:**
1. Improve image quality (300 DPI minimum)
2. Enhance contrast and brightness
3. Remove background noise
4. Try different OCR backend (EasyOCR for complex cases)
5. Specify correct language
6. Ensure text orientation is correct

### Out of Memory
**Problem:** OCR process runs out of memory

**Solutions:**
```python
# Use lighter backends
reader = DocumentReader(ocr_backend='tesseract')  # Less memory

# Process images in batches
# Release memory between batches
import gc

for batch in image_batches:
    process_batch(batch)
    gc.collect()

# Reduce image size
from PIL import Image
img = Image.open('large_image.png')
img = img.resize((img.width // 2, img.height // 2))
img.save('smaller_image.png')
```

### Slow Performance
**Problem:** OCR is too slow

**Solutions:**
```python
# Use fastest backend
reader = DocumentReader(ocr_backend='paddleocr')

# Enable GPU acceleration (if available)
# For PaddleOCR:
from paddleocr import PaddleOCR
ocr = PaddleOCR(use_gpu=True)

# For EasyOCR:
import easyocr
reader_easyocr = easyocr.Reader(['en'], gpu=True)

# Process lower resolution for speed
# Reduce DPI from 300 to 150 for faster processing
```

## Advanced Usage

### Custom OCR Engine Configuration
```python
from src.ocr_config import OCREngine

# Create custom OCR engine
engine = OCREngine(backend='tesseract', language='eng')

# Extract text
text = engine.extract_text('document.png')

# Get confidence
confidence = engine.get_confidence_score('document.png')
print(f"Confidence: {confidence:.2%}")
```

### Listing Available Options
```python
from src.ocr_config import list_ocr_backends, OCRRegistry

# Show all backends
list_ocr_backends()

# Get backend details
backends = OCRRegistry.list_backends()
for backend_key in backends:
    info = OCRRegistry.get_backend_info(backend_key)
    print(info)
```

### Integration with NLP Pipeline
```python
from src.document_reader import DocumentReader
from src.information_retriever import InformationRetriever
from src.summarizer import Summarizer
from src.table_extractor import TableExtractor

# 1. Extract text from scanned document
reader = DocumentReader(ocr_backend='tesseract')
text = reader.read('scanned_report.pdf')

# 2. Summarize extracted text
summarizer = Summarizer()
summary = summarizer.summarize(text, method='extractive', max_sentences=3)

# 3. Extract and search information
retriever = InformationRetriever()
retriever.index_document(text)
results = retriever.search("financial performance", method="keyword")

# 4. Extract tables
extractor = TableExtractor()
tables = extractor.extract_tables(text)
for i, table in enumerate(tables):
    extractor.export_to_csv(table, f'table_{i}.csv')
```

## Language Support

### Common Language Codes

| Language | Code | Tesseract | EasyOCR | PaddleOCR |
|----------|------|-----------|---------|-----------|
| English | eng | ✅ | ✅ | ✅ |
| Spanish | spa | ✅ | ✅ | ✅ |
| French | fra | ✅ | ✅ | ✅ |
| German | deu | ✅ | ✅ | ✅ |
| Italian | ita | ✅ | ✅ | ✅ |
| Portuguese | por | ✅ | ✅ | ✅ |
| Chinese (Simplified) | chi_sim | ✅ | ✅ | ✅ |
| Chinese (Traditional) | chi_tra | ✅ | ✅ | ✅ |
| Japanese | jpn | ✅ | ✅ | ✅ |
| Korean | kor | ✅ | ✅ | ✅ |
| Arabic | ara | ✅ | ✅ | ✅ |
| Hindi | hin | ✅ | ✅ | ✅ |
| Russian | rus | ✅ | ✅ | ✅ |

### Multi-script Documents
```python
# For documents with multiple languages
reader = DocumentReader(ocr_backend='tesseract', ocr_language='eng+fra')
text = reader.read('bilingual_document.png')
```

## Best Practices

1. **Start with Tesseract** - It's reliable and works well for most cases
2. **Upgrade for accuracy** - Use EasyOCR for challenging documents
3. **Use PaddleOCR for production** - Good balance of speed and accuracy
4. **Prepare images properly** - 300 DPI, good contrast, clean images
5. **Specify language** - Always set the correct language for best results
6. **Check confidence** - Validate OCR quality with confidence scores
7. **Pre-process when needed** - Enhance images for better results
8. **Batch intelligently** - Process multiple files efficiently

## References

- [Tesseract OCR Documentation](https://tesseract-ocr.github.io/)
- [EasyOCR GitHub](https://github.com/JaidedAI/EasyOCR)
- [TrOCR Paper](https://arxiv.org/abs/2109.10282)
- [PaddleOCR Documentation](https://github.com/PaddlePaddle/PaddleOCR)