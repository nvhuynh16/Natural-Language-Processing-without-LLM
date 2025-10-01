"""
Test PDF Analysis: Testing different extraction methods on 753-95.pdf
Analyzing model error components
"""

from src.document_reader import DocumentReader
from src.information_retriever import InformationRetriever
from src.summarizer import Summarizer
from src.table_extractor import TableExtractor
from pathlib import Path
import time


def test_pdf_extraction_methods():
    """Test different methods of extracting text from the PDF"""

    pdf_path = 'tests/753-95.pdf'

    print("=" * 80)
    print("PDF Analysis: Testing Extraction Methods")
    print("=" * 80)
    print(f"File: {pdf_path}")
    print(f"Size: {Path(pdf_path).stat().st_size / 1024:.1f} KB")
    print()

    results = {}

    # Method 1: Text-based PDF extraction (pdfplumber)
    print("Method 1: Text-based PDF Extraction (pdfplumber)")
    print("-" * 80)
    try:
        start_time = time.time()
        reader = DocumentReader()
        text = reader.read(pdf_path)
        elapsed = time.time() - start_time

        metadata = reader.get_metadata()

        results['text_extraction'] = {
            'success': True,
            'time': elapsed,
            'length': len(text),
            'word_count': metadata.get('word_count', 0),
            'line_count': metadata.get('line_count', 0),
            'text_sample': text[:500] if text else "No text extracted"
        }

        print(f"[SUCCESS]")
        print(f"  Time: {elapsed:.2f}s")
        print(f"  Characters: {len(text):,}")
        print(f"  Words: {metadata.get('word_count', 0):,}")
        print(f"  Lines: {metadata.get('line_count', 0):,}")
        print(f"\n  Sample:")
        print(f"  {text[:300]}..." if text else "  (No text)")

    except Exception as e:
        results['text_extraction'] = {'success': False, 'error': str(e)}
        print(f"[FAILED]: {e}")

    print("\n" + "=" * 80)

    # Method 2: OCR-based extraction (if text extraction failed or yielded little)
    if results.get('text_extraction', {}).get('length', 0) < 1000:
        print("\nMethod 2: OCR-based Extraction (Tesseract)")
        print("-" * 80)
        print("(Low text content detected, trying OCR...)")

        try:
            start_time = time.time()
            reader_ocr = DocumentReader(ocr_backend='tesseract')
            text_ocr = reader_ocr.read(pdf_path, use_ocr=True)
            elapsed = time.time() - start_time

            metadata_ocr = reader_ocr.get_metadata()

            results['ocr_extraction'] = {
                'success': True,
                'time': elapsed,
                'length': len(text_ocr),
                'word_count': metadata_ocr.get('word_count', 0),
                'confidence': metadata_ocr.get('ocr_confidence', 'N/A'),
                'text_sample': text_ocr[:500] if text_ocr else "No text"
            }

            print(f"[SUCCESS]")
            print(f"  Time: {elapsed:.2f}s")
            print(f"  Characters: {len(text_ocr):,}")
            print(f"  Words: {metadata_ocr.get('word_count', 0):,}")
            if 'ocr_confidence' in metadata_ocr:
                print(f"  Confidence: {metadata_ocr['ocr_confidence']:.1%}")

        except Exception as e:
            results['ocr_extraction'] = {'success': False, 'error': str(e)}
            print(f"[FAILED]: {e}")

    return results


def extract_model_error_components(text):
    """Extract information about model error components using NLP"""

    print("\n" + "=" * 80)
    print("NLP Analysis: Extracting Model Error Components")
    print("=" * 80)

    if not text or len(text) < 100:
        print("[FAILED] Insufficient text for analysis")
        return None

    # Use information retrieval to find relevant passages
    retriever = InformationRetriever()
    retriever.index_document(text)

    queries = [
        "model error",
        "error components",
        "sources of error",
        "bias variance",
        "measurement error",
        "systematic error",
        "random error"
    ]

    findings = {}

    print("\n1. Keyword Search for Model Error Mentions:")
    print("-" * 80)

    for query in queries:
        results = retriever.search(query, method="keyword", max_results=3)
        if results:
            findings[query] = results
            print(f"\n  Query: '{query}' - Found {len(results)} matches")
            for i, result in enumerate(results[:2], 1):
                print(f"    [{i}] Score: {result['score']:.1f}")
                print(f"        {result['text'][:150]}...")

    # Summarize key sections
    print("\n\n2. Extractive Summary of Key Concepts:")
    print("-" * 80)

    summarizer = Summarizer()

    # Get overview summary
    try:
        summary = summarizer.summarize(text, method="extractive", max_sentences=5)
        print(f"\n  Overview Summary:")
        print(f"  {summary}")

        stats = summarizer.get_statistics()
        print(f"\n  Compression: {stats['compression_ratio']:.1%}")
    except Exception as e:
        print(f"  [FAILED] Summarization: {e}")

    # Extract tables
    print("\n\n3. Table Extraction (Error Components):")
    print("-" * 80)

    extractor = TableExtractor()
    tables = extractor.extract_tables(text)

    if tables:
        print(f"  Found {len(tables)} table(s)")
        for i, table in enumerate(tables[:3], 1):
            print(f"\n  Table {i}:")
            print(f"    Columns: {', '.join(table['headers'][:5])}")
            print(f"    Rows: {len(table['rows'])}")

            # Show first few rows
            if table['rows']:
                print(f"    Sample data:")
                for row in table['rows'][:3]:
                    print(f"      {row[:3]}")
    else:
        print("  No tables detected")

    return {
        'findings': findings,
        'summary': summary if 'summary' in locals() else None,
        'tables': tables
    }


def main():
    print("\n" + "=" * 80)
    print("COMPREHENSIVE PDF ANALYSIS")
    print("Testing Different Extraction and Analysis Methods")
    print("=" * 80)
    print()

    # Test extraction methods
    extraction_results = test_pdf_extraction_methods()

    # Determine best extraction
    text = None
    best_method = None

    if extraction_results.get('text_extraction', {}).get('success'):
        text = extraction_results['text_extraction']['text_sample']
        # Try to get full text
        reader = DocumentReader()
        text = reader.read('tests/753-95.pdf')
        best_method = 'text_extraction'
    elif extraction_results.get('ocr_extraction', {}).get('success'):
        # Try OCR for full text
        reader = DocumentReader(ocr_backend='tesseract')
        text = reader.read('tests/753-95.pdf', use_ocr=True)
        best_method = 'ocr_extraction'

    if text and len(text) > 100:
        # Perform NLP analysis
        analysis_results = extract_model_error_components(text)

        # Generate final report
        print("\n\n" + "=" * 80)
        print("FINAL ANALYSIS REPORT")
        print("=" * 80)

        print(f"\nBest Extraction Method: {best_method}")
        print(f"Total Text Length: {len(text):,} characters")
        print(f"Words: {len(text.split()):,}")

        if analysis_results and analysis_results.get('findings'):
            print(f"\nModel Error Component Mentions:")
            for query, results in analysis_results['findings'].items():
                print(f"  - '{query}': {len(results)} occurrences")

        if analysis_results and analysis_results.get('tables'):
            print(f"\nTables Extracted: {len(analysis_results['tables'])}")

        print("\n" + "=" * 80)
        print("Analysis Complete!")
        print("=" * 80)

    else:
        print("\n[FAILED] Could not extract sufficient text for analysis")
        print("  This may be a scanned PDF requiring OCR")
        print("  Install OCR dependencies: pip install pytesseract pdf2image")


if __name__ == "__main__":
    main()