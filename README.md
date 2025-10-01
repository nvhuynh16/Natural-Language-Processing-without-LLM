# Document Analyzer: Classical NLP for Information Retrieval

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: professional](https://img.shields.io/badge/code%20style-professional-brightgreen.svg)](https://github.com/ambv/black)

A professional Python library for efficient document processing and information retrieval using classical NLP techniques. **No Large Language Models (LLMs) required** – designed for fast, resource-efficient document analysis without API calls or GPU dependencies.

---

## 📋 Table of Contents

- [Executive Summary](#executive-summary)
- [Problem Statement](#problem-statement)
- [Solution Overview](#solution-overview)
- [Key Features](#key-features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [Performance Benchmarks](#performance-benchmarks)
- [Limitations & Alternatives](#limitations--alternatives)
- [Technical Background](#technical-background)
- [License](#license)
- [Contributing](#contributing)

---

## Executive Summary

This library fills a critical gap in document processing: **providing fast, reliable information retrieval without the overhead, cost, and complexity of Large Language Models**. While LLMs excel at complex reasoning tasks, many document processing workflows require only efficient text extraction, summarization, and search – tasks where classical NLP techniques offer superior speed and resource efficiency.

**Key Advantages Over LLM-based Solutions:**
- ⚡ **14x faster** than deep learning OCR alternatives
- 💰 **Zero API costs** – runs entirely locally
- 🖥️ **CPU-only** – no GPU required
- 📦 **Lightweight** – minimal dependencies
- 🔒 **Private** – no data leaves your system
- 🎯 **Deterministic** – consistent, reproducible results

---

## Problem Statement

Modern document processing faces several challenges:

1. **LLM Dependency**: Many document analysis tools require expensive LLM APIs (OpenAI, Anthropic, etc.)
2. **Resource Constraints**: Deep learning models demand GPU resources unavailable in many environments
3. **Latency Issues**: API calls introduce network latency, hindering real-time applications
4. **Privacy Concerns**: Sending sensitive documents to third-party APIs poses security risks
5. **Operational Costs**: Per-token pricing makes large-scale document processing expensive

**Gap in the Market**: There exists a need for fast, accurate document processing that doesn't require LLMs but still provides reliable information retrieval, summarization, and OCR capabilities.

---

## Solution Overview

This library leverages **classical NLP techniques** and **efficient algorithms** to provide document processing capabilities without LLMs:

| Capability | Our Approach | Traditional Alternative | Benefit |
|------------|--------------|------------------------|---------|
| **Text Extraction** | Tesseract OCR | Deep learning OCR | 14x faster, CPU-only |
| **Summarization** | TextRank algorithm | GPT-3.5/4 API | Zero cost, deterministic |
| **Search** | TF-IDF ranking | Embedding models | Instant indexing, low memory |
| **Keyword Extraction** | Statistical methods | LLM prompting | No API calls, consistent |

**Use Cases:**
- 📄 Academic research paper analysis
- 📊 Business report summarization
- 🔍 Legal document search
- 📋 Invoice and receipt processing
- 📚 Technical documentation indexing
- 🗂️ Archive digitization

---

## Key Features

### 🚀 Core Capabilities

#### 1. **Document Loading**
Load documents from multiple sources with automatic format detection:

```python
from src.document_analyzer import DocumentAnalyzer

analyzer = DocumentAnalyzer()

# From text string
analyzer.load_text("Your document text here...")

# From file (auto-detects format)
analyzer.load_from_file("document.pdf")

# From PDF with OCR
analyzer.load_from_pdf("scanned.pdf", use_ocr=True, dpi=300)

# From image
analyzer.load_from_image("receipt.png")
```

**Supported Formats:**
- Text: `.txt` (UTF-8, ASCII)
- PDF: `.pdf` (text-based and scanned)
- Images: `.png`, `.jpg`, `.jpeg`, `.tiff`, `.bmp`

#### 2. **Information Retrieval**
Query documents using keyword-based or semantic search:

```python
# Keyword search (TF-IDF based)
results = analyzer.search("machine learning", method="keyword", max_results=5)

# Semantic search (requires sentence-transformers)
results = analyzer.search("artificial intelligence", method="semantic", max_results=5)

for r in results:
    print(f"Score: {r['score']:.3f} | {r['text'][:100]}...")
```

#### 3. **Text Summarization**
Generate concise summaries using extractive or abstractive methods:

```python
# Extractive (fast, no model required)
summary = analyzer.summarize(method="extractive", max_sentences=5)

# Extractive with compression ratio
summary = analyzer.summarize(method="extractive", ratio=0.3)  # 30% of original

# Abstractive (requires transformer model - uses fixed length)
summary = analyzer.summarize(method="abstractive")
```

#### 4. **Table Extraction**
Extract and export tables from documents:

```python
# Extract tables
tables = analyzer.extract_tables()

# Export to CSV
csv_files = analyzer.export_tables_to_csv(output_dir="output/")
```

#### 5. **Document Statistics**
Get comprehensive document metrics:

```python
stats = analyzer.get_statistics()
print(f"Words: {stats['word_count']}")
print(f"Sentences: {stats['sentence_count']}")
print(f"Average word length: {stats['avg_word_length']:.2f}")
```

---

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- (Optional) Tesseract OCR for image/PDF processing

### Basic Installation

```bash
# Clone repository
git clone https://github.com/yourusername/NLP-Document-Analyzer.git
cd NLP-Document-Analyzer

# Install core dependencies
pip install -r requirements.txt
```

### Minimal Installation (No ML Models)

For keyword search, extractive summarization, and table extraction only:

```bash
pip install -r requirements-minimal.txt
```

This installs:
- `numpy` - numerical computing
- `pandas` - data manipulation
- `nltk` - text processing
- `PyPDF2` - PDF reading
- `pdfplumber` - PDF table extraction

### Full Installation (With OCR)

For OCR support, install Tesseract:

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
pip install pytesseract pdf2image
```

**macOS:**
```bash
brew install tesseract
pip install pytesseract pdf2image
```

**Windows:**
1. Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install and note the installation path (e.g., `C:\Program Files\Tesseract-OCR`)
3. Install Python packages:
```bash
pip install pytesseract pdf2image
```

### Optional: Semantic Search

For semantic search capabilities:

```bash
pip install sentence-transformers
```

---

## Quick Start

### Basic Usage Example

```python
from src.document_analyzer import DocumentAnalyzer

# Initialize analyzer
analyzer = DocumentAnalyzer()

# Load a document
analyzer.load_from_file("research_paper.pdf", use_ocr=True)

# Get document statistics
stats = analyzer.get_statistics()
print(f"Loaded document: {stats['word_count']} words, {stats['sentence_count']} sentences")

# Search for relevant information
results = analyzer.search("neural networks", method="keyword", max_results=3)
print("\nSearch Results:")
for i, result in enumerate(results, 1):
    print(f"{i}. [Score: {result['score']:.3f}] {result['text'][:150]}...")

# Generate summary
summary = analyzer.summarize(method="extractive", max_sentences=5)
print(f"\nSummary:\n{summary}")
```

### Advanced Usage Example

```python
from src.document_analyzer import DocumentAnalyzer

# Initialize with semantic search enabled
analyzer = DocumentAnalyzer(use_semantic_search=True)

# Load PDF with specific page range
status, text = analyzer.load_from_pdf(
    "technical_report.pdf",
    use_ocr=True,
    dpi=300,  # High-quality OCR
    first_page=10,
    last_page=20
)

print(f"Extraction status: {status}")
print(f"Extracted {len(text.split())} words from pages 10-20")

# Perform semantic search (finds conceptually similar text)
results = analyzer.search(
    "How does the system improve efficiency?",
    method="semantic",
    max_results=5
)

for r in results:
    print(f"\nRelevance: {r['score']:.3f}")
    print(f"Text: {r['text']}")

# Extract and export tables
tables = analyzer.extract_tables()
if tables:
    csv_files = analyzer.export_tables_to_csv(output_dir="data/output/")
    print(f"\nExported {len(csv_files)} tables to CSV")
```

---

## API Documentation

### `DocumentAnalyzer`

Main interface for document processing.

#### Initialization

```python
DocumentAnalyzer(
    use_semantic_search: bool = False,
    cache_embeddings: bool = True
)
```

**Parameters:**
- `use_semantic_search` (bool): Enable semantic search using sentence embeddings. Requires `sentence-transformers`.
- `cache_embeddings` (bool): Cache document embeddings for faster repeated queries.

#### Methods

##### `load_text(text, metadata=None)`

Load document from text string.

**Parameters:**
- `text` (str): Document text
- `metadata` (dict, optional): Additional metadata

**Returns:** None

---

##### `load_from_file(file_path, use_ocr=False)`

Load document from file (auto-detects format).

**Parameters:**
- `file_path` (str): Path to document file
- `use_ocr` (bool): Use OCR for PDFs and images

**Returns:** `(status, text)` tuple

**Raises:**
- `FileNotFoundError`: File doesn't exist
- `ValueError`: Unsupported format

---

##### `load_from_pdf(pdf_path, use_ocr=False, dpi=200, first_page=None, last_page=None)`

Load document from PDF with optional OCR.

**Parameters:**
- `pdf_path` (str): Path to PDF file
- `use_ocr` (bool): Force OCR processing
- `dpi` (int): Image resolution for OCR (default: 200)
- `first_page` (int): First page to process (1-indexed)
- `last_page` (int): Last page to process

**Returns:** `(status, text)` tuple where status is 'direct_success', 'ocr_success', or 'failed'

---

##### `load_from_image(image_path, dpi=None)`

Load document from image using OCR.

**Parameters:**
- `image_path` (str): Path to image file
- `dpi` (int, optional): DPI for OCR

**Returns:** `(status, text)` tuple

---

##### `search(query, method='keyword', max_results=5)`

Search for relevant passages in document.

**Parameters:**
- `query` (str): Search query
- `method` (str): 'keyword' (TF-IDF) or 'semantic' (embeddings)
- `max_results` (int): Maximum results to return

**Returns:** List of dicts with keys: `text`, `score`, `position`

**Raises:**
- `ValueError`: No document loaded or semantic search unavailable

---

##### `summarize(method='extractive', max_sentences=5, ratio=None)`

Generate document summary.

**Parameters:**
- `method` (str): 'extractive' (sentence selection) or 'abstractive' (text generation)
- `max_sentences` (int): Max sentences for extractive (default: 5)
- `ratio` (float): Compression ratio (0.0-1.0) for extractive, alternative to max_sentences

**Returns:** Summary text (str)

**Note:** Abstractive summarization uses a fixed max_length internally (not user-configurable)

---

##### `extract_tables()`

Extract tables from document.

**Returns:** List of tables (each table is a list of rows)

---

##### `export_tables_to_csv(output_dir='data/output', prefix='table')`

Export tables to CSV files.

**Parameters:**
- `output_dir` (str): Output directory
- `prefix` (str): Filename prefix

**Returns:** List of created file paths

---

##### `get_statistics()`

Get document statistics.

**Returns:** Dict with keys:
- `char_count` (int): Character count
- `word_count` (int): Word count
- `sentence_count` (int): Sentence count
- `avg_word_length` (float): Average word length
- `source` (str): Document source
- Additional metadata fields

---

##### `reset()`

Clear loaded document and reset state.

---

## Performance Benchmarks

### OCR Engine Comparison

We tested 5 free Python OCR engines on a 5-page PDF (pages 11-15 from a technical document):

| Engine | Time | Per Page | Characters | Words | vs Tesseract |
|--------|------|----------|------------|-------|--------------|
| **Tesseract** ⭐ | 9.3s | 1.9s | 13,731 | 2,172 | **Baseline** |
| EasyOCR | 34.1s | 6.8s | 13,667 | 2,163 | 3.7x slower |
| PaddleOCR | 118.7s | 23.7s | 13,696 | 2,174 | 12.7x slower |
| docTR | 132.8s | 26.6s | 13,693 | 2,173 | 14.2x slower |
| Surya OCR | N/A | N/A | N/A | N/A | ❌ API issues |

**Key Findings:**
- ✅ **Tesseract is 14x faster** than the slowest alternative
- ✅ **Text extraction quality is nearly identical** across all engines (<0.5% variance)
- ✅ **No accuracy benefit** from slower deep learning alternatives for clean documents
- ✅ **Resource efficient**: Tesseract uses minimal CPU and memory

**Recommendation:** Use Tesseract for general-purpose OCR. Consider alternatives only for:
- Extremely poor quality scans
- Handwritten text
- Complex non-standard layouts

### NLP Method Comparison

We tested 6 NLP approaches for bullet point extraction from the same 5-page document:

| Method | Rating | Informativeness | Coherence | Coverage | Conciseness | Relevance |
|--------|--------|----------------|-----------|----------|-------------|-----------|
| **Extractive-10** ⭐ | 4.6/5.0 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Extractive-5 | 4.2/5.0 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Keyword-Based | 4.2/5.0 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Topic-Clustering | 4.2/5.0 | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| High-Relevance | 4.0/5.0 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

**Winner:** Extractive Summarization (10 sentences)
- Most comprehensive and coherent
- Best balance of detail and readability
- No ML model required
- Deterministic results

**Detailed Reports:**
- OCR Comparison: `data/reports/COMPLETE_OCR_COMPARISON.md`
- NLP Comparison: `data/output/nlp_methods_comparison.txt`

---

## Limitations & Alternatives

### When to Use This Library

✅ **Good fit for:**
- Clean, well-formatted documents
- Batch processing large document collections
- Resource-constrained environments (no GPU)
- Privacy-sensitive applications (on-premises processing)
- Cost-sensitive projects (no API fees)
- Real-time processing requirements (low latency)

### When to Consider LLMs Instead

❌ **LLMs may be better for:**
- Complex reasoning tasks (e.g., "Why did the author argue X?")
- Cross-document synthesis
- Nuanced interpretation of ambiguous text
- Creative summarization with rephrasing
- Multi-step analysis workflows
- Documents with highly complex layouts

### OCR Limitations

⚠️ **OCR Warning**: The built-in Tesseract OCR is optimized for **simple, clean documents**. For challenging use cases, consider:

**Low-Quality Scans:**
- ❌ This library: May produce garbled text
- ✅ Better: Azure Computer Vision, Google Cloud Vision API
- ✅ Best: LLM Vision models (GPT-4 Vision, Claude Vision)

**Handwritten Text:**
- ❌ This library: Not designed for handwriting
- ✅ Better: Microsoft Azure Read API
- ✅ Best: Specialized handwriting recognition services

**Complex Layouts:**
- ❌ This library: May lose structure
- ✅ Better: Adobe PDF Services API
- ✅ Best: Document Intelligence models (LayoutLM, Donut)

**Multi-language Mixed Documents:**
- ⚠️ This library: Supports 100+ languages but single language per document
- ✅ Better: Google Cloud Vision (auto-detects languages)

### Recommended Alternatives by Use Case

| Use Case | Alternative Solution | When to Use |
|----------|---------------------|-------------|
| Complex OCR | GPT-4 Vision, Claude Vision | Poor scans, complex layouts |
| Document Understanding | LangChain + OpenAI | Multi-step reasoning needed |
| Legal Analysis | Specialized legal AI (Kira, eBrevia) | Contract analysis, due diligence |
| Academic Research | Semantic Scholar API + this library | Large-scale paper analysis |
| Enterprise Search | Elasticsearch + this library | Petabyte-scale document search |

---

## Technical Background

### Algorithms & Techniques

This library implements classical NLP algorithms that have been proven effective over decades:

#### 1. **TF-IDF (Term Frequency-Inverse Document Frequency)**

Used for keyword extraction and search ranking [1].

**Formula:**
```
TF-IDF(t,d,D) = TF(t,d) × IDF(t,D)
where:
  TF(t,d) = frequency of term t in document d
  IDF(t,D) = log(N / |{d ∈ D : t ∈ d}|)
  N = total number of documents
```

**Advantages:**
- Fast computation (O(n) for indexing)
- No training required
- Interpretable results
- Language-agnostic

**References:**
[1] Salton, G., & Buckley, C. (1988). "Term-weighting approaches in automatic text retrieval." *Information Processing & Management*, 24(5), 513-523.

#### 2. **TextRank**

Graph-based algorithm for extractive summarization [2].

**Algorithm:**
1. Build graph where sentences are nodes
2. Connect sentences based on word overlap
3. Run PageRank to find important sentences
4. Select top-ranked sentences for summary

**Advantages:**
- Unsupervised (no training data needed)
- Captures sentence importance naturally
- Fast (O(n²) for small documents)

**References:**
[2] Mihalcea, R., & Tarau, P. (2004). "TextRank: Bringing order into text." *Proceedings of EMNLP*, 404-411.

#### 3. **Tesseract OCR**

Open-source OCR engine developed by HP and improved by Google [3].

**Architecture:**
- Line and word detection
- Character segmentation
- LSTM-based character recognition
- Language model integration

**Advantages:**
- Mature (15+ years of development)
- 100+ language support
- No GPU required
- High accuracy on clean text

**References:**
[3] Smith, R. (2007). "An Overview of the Tesseract OCR Engine." *Ninth International Conference on Document Analysis and Recognition (ICDAR 2007)*, vol. 2, pp. 629-633.

#### 4. **Sentence Embeddings (Optional)**

For semantic search, we use Sentence-BERT [4]:

**Architecture:**
- Siamese BERT networks
- Cosine similarity for comparison
- Fine-tuned for semantic textual similarity

**References:**
[4] Reimers, N., & Gurevych, I. (2019). "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks." *Proceedings of EMNLP*.

### Performance Characteristics

| Operation | Time Complexity | Space Complexity | Notes |
|-----------|----------------|------------------|-------|
| Document indexing | O(n·m) | O(n·v) | n=docs, m=avg doc length, v=vocab size |
| Keyword search | O(k·log n) | O(1) | k=query terms, n=docs |
| Extractive summary | O(s²) | O(s) | s=sentences |
| OCR | O(p·w·h) | O(w·h) | p=pages, w=width, h=height |

---

## Project Structure

```
NLP-Document-Analyzer/
├── src/                         # Core library modules
│   ├── __init__.py
│   ├── document_analyzer.py     # Main API interface
│   ├── document_reader.py       # File reading and OCR
│   ├── information_retriever.py # Search and keyword extraction
│   ├── summarizer.py            # Text summarization
│   ├── table_extractor.py       # Table detection and export
│   ├── model_config.py          # ML model configurations
│   └── ocr_config.py            # OCR backend configurations
├── tests/                       # Unit tests
│   ├── test_document_analyzer.py
│   ├── test_document_reader.py
│   ├── test_information_retriever.py
│   ├── test_summarizer.py
│   └── test_table_extractor.py
├── scripts/                     # Utility scripts
│   ├── comparison/              # Benchmark scripts
│   ├── extract_*.py             # Information extraction
│   ├── analyze_*.py             # Analysis scripts
│   └── run_*.py                 # Main execution scripts
├── data/
│   ├── sample_documents/        # Example documents
│   ├── output/                  # Generated results
│   └── reports/                 # Analysis reports
├── notebooks/                   # Jupyter notebooks
├── requirements.txt             # Core dependencies
├── requirements-minimal.txt     # Minimal install
├── requirements-ocr.txt         # OCR dependencies
├── setup.py                     # Package setup
├── LICENSE                      # MIT License
├── README.md                    # This file
└── claude.md                    # Development notes
```

---

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

### MIT License Summary

```
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software.
```

**What this means:**
- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ✅ Private use allowed
- ⚠️ No warranty provided
- ⚠️ Authors not liable

---

## Contributing

Contributions are welcome! This project follows professional development practices:

### Development Setup

```bash
# Clone repository
git clone https://github.com/nvhuynh16/Natural-Language-Processing-without-LLM.git
cd NLP-Document-Analyzer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8
```

### Code Quality Standards

- **Testing**: Minimum 80% code coverage
- **Style**: PEP 8 compliance (enforced by `black` and `flake8`)
- **Documentation**: NumPy-style docstrings for all public APIs
- **Type Hints**: Use type hints for function signatures
- **Git**: Conventional commit messages

### Contribution Workflow

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Write** tests for your changes (TDD approach)
4. **Implement** your feature
5. **Ensure** all tests pass (`pytest tests/ -v`)
6. **Format** code (`black src/ tests/`)
7. **Lint** code (`flake8 src/ tests/`)
8. **Commit** changes (`git commit -m 'Add amazing feature'`)
9. **Push** to branch (`git push origin feature/amazing-feature`)
10. **Open** a Pull Request

### Testing Requirements

All PRs must:
- ✅ Pass all existing tests
- ✅ Include tests for new features
- ✅ Maintain >80% code coverage
- ✅ Include docstring documentation
- ✅ Pass `black` and `flake8` checks

---

## Citation

If you use this library in academic research, please cite:

```bibtex
@software{nlp_document_analyzer,
  title={Document Analyzer: Classical NLP for Information Retrieval},
  author={Nen Huynh},
  year={2025},
  url={https://github.com/nvhuynh16/Natural-Language-Processing-without-LLM},
  license={MIT}
}
```

---

## Acknowledgments

This project builds upon decades of NLP research:

- **TF-IDF**: Salton & Buckley (1988)
- **TextRank**: Mihalcea & Tarau (2004)
- **Tesseract OCR**: HP Labs, Google (2006-present)
- **Sentence-BERT**: Reimers & Gurevych (2019)

---

<div align="center">

**Built with Test-Driven Development principles for reliability and maintainability.**

*No LLMs were harmed (or used) in the making of this library.* 😄

[⬆ Back to Top](#document-analyzer-classical-nlp-for-information-retrieval)

</div>
