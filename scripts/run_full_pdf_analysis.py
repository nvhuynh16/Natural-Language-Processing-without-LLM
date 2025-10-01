"""
Run Full PDF Analysis with OCR - Process all 87 pages
"""

import os
import sys
import pytesseract

# Configure Tesseract path for Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Configure poppler path for pdf2image (via MiKTeX)
os.environ['PATH'] = r'C:\Users\darks\AppData\Local\Programs\MiKTeX\miktex\bin\x64' + os.pathsep + os.environ.get('PATH', '')

print("=" * 80)
print("FULL PDF ANALYSIS - ALL 87 PAGES")
print("=" * 80)
print(f"Tesseract: {pytesseract.get_tesseract_version()}")
print(f"Processing time estimate: 3-5 minutes for 87 pages")
print()

import PyPDF2
from pathlib import Path
import time
from src.information_retriever import InformationRetriever
from src.summarizer import Summarizer
from src.table_extractor import TableExtractor

def extract_with_ocr_full(pdf_path):
    """Extract text using OCR from all pages"""
    print(f"Extracting all pages from {pdf_path}...")
    print("=" * 80)

    try:
        from pdf2image import convert_from_path
        import pytesseract

        start_time = time.time()

        # Convert all pages to images
        print("Converting PDF pages to images...")
        pages = convert_from_path(pdf_path, dpi=200)
        num_pages = len(pages)
        print(f"Converted {num_pages} pages to images")

        print("\nRunning OCR with Tesseract...")
        all_text = ""

        for i, page_image in enumerate(pages, 1):
            if i % 10 == 0 or i == 1:
                print(f"  Processing page {i}/{num_pages}...")
            text = pytesseract.image_to_string(page_image)
            all_text += f"\n--- Page {i} ---\n{text}\n"

        elapsed = time.time() - start_time

        print(f"\n[SUCCESS] OCR Complete!")
        print(f"Time: {elapsed:.1f}s ({elapsed/60:.1f} minutes)")
        print(f"Extracted {len(all_text):,} characters")
        print(f"Words: {len(all_text.split()):,}")

        return 'ocr_success', all_text

    except Exception as e:
        print(f"[FAILED] OCR: {e}")
        return 'ocr_failed', str(e)


def analyze_text_comprehensive(text):
    """Comprehensive analysis of extracted text"""

    print("\n" + "=" * 80)
    print("COMPREHENSIVE NLP ANALYSIS")
    print("=" * 80)

    if not text or len(text) < 50:
        print("[FAILED] Insufficient text for analysis")
        return None

    print(f"\nText Statistics:")
    print(f"  Characters: {len(text):,}")
    print(f"  Words: {len(text.split()):,}")
    print(f"  Lines: {len(text.splitlines()):,}")

    # Index document
    print("\n1. Indexing Document for Information Retrieval...")
    print("-" * 80)
    retriever = InformationRetriever()
    retriever.index_document(text)
    print(f"  Indexed {len(text.split()):,} words")

    # Search for model error components
    print("\n2. Searching for Model Error Components:")
    print("-" * 80)

    search_terms = {
        "Model Error": ["model error", "modeling error", "error model"],
        "Systematic Error": ["systematic error", "systematic errors"],
        "Random Error": ["random error", "random errors"],
        "Bias": ["bias", "biased"],
        "Variance": ["variance", "variability"],
        "Approximation Error": ["approximation error"],
        "Estimation Error": ["estimation error", "estimation errors"],
        "Generalization Error": ["generalization", "generalization error"],
        "Prediction Error": ["prediction error", "predictive error"],
        "Measurement Error": ["measurement error", "measurement errors"],
        "Specification Error": ["specification error", "misspecification"],
        "Sampling Error": ["sampling error"],
        "Observation Error": ["observation error"],
        "Calibration Error": ["calibration error", "calibration"]
    }

    findings = {}

    for category, terms in search_terms.items():
        category_results = []
        for term in terms:
            results = retriever.search(term, method="keyword", max_results=5)
            if results:
                category_results.extend(results)

        if category_results:
            # Remove duplicates
            seen = set()
            unique_results = []
            for r in category_results:
                if r['text'] not in seen:
                    seen.add(r['text'])
                    unique_results.append(r)

            unique_results.sort(key=lambda x: x['score'], reverse=True)
            findings[category] = unique_results[:5]  # Top 5

            print(f"\n  {category}: {len(unique_results)} mentions")
            if unique_results:
                top = unique_results[0]
                print(f"    Top score: {top['score']:.1f}")
                preview = top['text'].replace('\n', ' ')[:200]
                print(f"    \"{preview}...\"")

    # Generate summary
    print("\n\n3. Document Summary (Extractive):")
    print("-" * 80)

    try:
        summarizer = Summarizer()
        summary = summarizer.summarize(text, method="extractive", max_sentences=15)
        print(summary)

        stats = summarizer.get_statistics()
        print(f"\nCompression: {stats['compression_ratio']:.1%}")

    except Exception as e:
        print(f"[FAILED]: {e}")
        summary = None

    # Extract tables
    print("\n\n4. Table Detection:")
    print("-" * 80)

    try:
        extractor = TableExtractor()
        tables = extractor.extract_tables(text)

        if tables:
            print(f"Found {len(tables)} table(s)\n")
            for i, table in enumerate(tables[:10], 1):
                print(f"  Table {i}:")
                print(f"    Columns: {', '.join(table['headers'][:8])}")
                print(f"    Rows: {len(table['rows'])}")
        else:
            print("No tables detected")

    except Exception as e:
        print(f"Table extraction error: {e}")
        tables = []

    return {
        'findings': findings,
        'summary': summary,
        'tables': tables
    }


def generate_final_report(analysis_results):
    """Generate comprehensive final report"""

    print("\n\n" + "=" * 80)
    print("FINAL COMPREHENSIVE REPORT: MODEL ERROR COMPONENTS")
    print("=" * 80)

    if not analysis_results or not analysis_results.get('findings'):
        print("\nNo significant findings")
        return

    findings = analysis_results['findings']

    print("\n" + "=" * 80)
    print("IDENTIFIED MODEL ERROR COMPONENTS (sorted by frequency)")
    print("=" * 80)

    # Sort by number of mentions
    sorted_findings = sorted(
        findings.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )

    for i, (component, results) in enumerate(sorted_findings, 1):
        print(f"\n{i}. {component.upper()}")
        print(f"   Total mentions: {len(results)}")
        if results:
            print(f"   Max relevance score: {max(r['score'] for r in results):.1f}")
            print(f"\n   Top 3 contexts:")
            for j, result in enumerate(results[:3], 1):
                context = result['text'].replace('\n', ' ')[:250]
                print(f"   [{j}] (Score: {result['score']:.1f})")
                print(f"       \"{context}...\"")

    # Summary section
    if analysis_results.get('summary'):
        print("\n\n" + "=" * 80)
        print("DOCUMENT SUMMARY")
        print("=" * 80)
        print(analysis_results['summary'])

    # Tables
    if analysis_results.get('tables'):
        print("\n\n" + "=" * 80)
        print("STRUCTURED DATA")
        print("=" * 80)
        print(f"Extracted {len(analysis_results['tables'])} table(s)")
        print("These may contain quantitative error analysis data")

    print("\n" + "=" * 80)
    print("Analysis Complete - Full 87-page document processed")
    print("=" * 80)


def main():
    pdf_path = 'tests/753-95.pdf'

    if not Path(pdf_path).exists():
        print(f"[FAILED] File not found: {pdf_path}")
        return

    file_size = Path(pdf_path).stat().st_size / (1024 * 1024)
    print(f"File: {pdf_path}")
    print(f"Size: {file_size:.1f} MB")
    print()

    # Extract with OCR (all pages)
    method, text = extract_with_ocr_full(pdf_path)

    if text and len(text) > 100:
        # Analyze the text
        analysis = analyze_text_comprehensive(text)

        # Generate final report
        if analysis:
            generate_final_report(analysis)

            # Save extracted text to file
            output_file = 'extracted_text_full.txt'
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"\nExtracted text saved to: {output_file}")

    else:
        print("\n[FAILED] Could not extract text")


if __name__ == "__main__":
    main()