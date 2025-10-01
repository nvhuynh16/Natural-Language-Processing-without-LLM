"""
PDF Analysis with OCR
Extract text from scanned PDF using OCR and analyze model error components
"""

import PyPDF2
from pathlib import Path
import time
from src.information_retriever import InformationRetriever
from src.summarizer import Summarizer
from src.table_extractor import TableExtractor


def try_text_extraction(pdf_path):
    """Try regular text extraction first"""
    print("Attempting text-based extraction...")

    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages[:5]:  # Sample first 5 pages
                page_text = page.extract_text()
                if page_text:
                    text += page_text

        if len(text.strip()) > 100:
            print(f"[SUCCESS] Found embedded text ({len(text)} chars)")
            return 'text', text
        else:
            print("[INFO] No embedded text found - PDF appears to be scanned")
            return 'ocr_needed', None

    except Exception as e:
        print(f"[FAILED] Text extraction: {e}")
        return 'error', None


def extract_with_ocr(pdf_path, max_pages=10):
    """Extract text using OCR"""
    print(f"\nAttempting OCR extraction (first {max_pages} pages for testing)...")
    print("=" * 80)

    try:
        # Try pdf2image + OCR
        from pdf2image import convert_from_path
        print("Converting PDF pages to images...")

        # Convert first few pages
        pages = convert_from_path(pdf_path, dpi=200, first_page=1, last_page=max_pages)
        print(f"Converted {len(pages)} pages to images")

        # Try pytesseract
        try:
            import pytesseract
            from PIL import Image

            print("Running OCR with Tesseract...")
            all_text = ""

            for i, page_image in enumerate(pages, 1):
                print(f"  Processing page {i}/{len(pages)}...")
                text = pytesseract.image_to_string(page_image)
                all_text += f"\n--- Page {i} ---\n{text}\n"

            print(f"\n[SUCCESS] OCR Complete!")
            print(f"Extracted {len(all_text)} characters")
            print(f"Words: {len(all_text.split()):,}")

            return 'ocr_success', all_text

        except ImportError:
            print("[INFO] pytesseract not available")
            return 'ocr_unavailable', None

    except ImportError:
        print("[INFO] pdf2image not available")
        print("Install: pip install pdf2image")
        print("Also requires poppler-utils system package")
        return 'ocr_unavailable', None

    except Exception as e:
        print(f"[FAILED] OCR: {e}")
        return 'ocr_failed', str(e)


def analyze_text_for_model_errors(text):
    """Analyze extracted text for model error components"""

    print("\n" + "=" * 80)
    print("ANALYZING TEXT FOR MODEL ERROR COMPONENTS")
    print("=" * 80)

    if not text or len(text) < 50:
        print("[FAILED] Insufficient text for analysis")
        return None

    print(f"\nText length: {len(text):,} characters")
    print(f"Words: {len(text.split()):,}")

    # Search for specific terms
    print("\n1. Keyword Search - Model Error Components:")
    print("-" * 80)

    retriever = InformationRetriever()
    retriever.index_document(text)

    # Comprehensive list of model error terms
    search_terms = {
        "Model Error": ["model error", "modeling error"],
        "Bias": ["bias", "systematic error"],
        "Variance": ["variance", "variability"],
        "Approximation Error": ["approximation error", "approximation"],
        "Estimation Error": ["estimation error", "estimation"],
        "Generalization Error": ["generalization", "generalization error"],
        "Prediction Error": ["prediction error", "predictive"],
        "Measurement Error": ["measurement error", "observation error"],
        "Specification Error": ["specification error", "misspecification"],
        "Sampling Error": ["sampling error", "sample"]
    }

    findings = {}

    for category, terms in search_terms.items():
        category_results = []
        for term in terms:
            results = retriever.search(term, method="keyword", max_results=3)
            if results:
                category_results.extend(results)

        if category_results:
            # Remove duplicates and sort by score
            seen = set()
            unique_results = []
            for r in category_results:
                if r['text'] not in seen:
                    seen.add(r['text'])
                    unique_results.append(r)

            unique_results.sort(key=lambda x: x['score'], reverse=True)
            findings[category] = unique_results[:3]  # Top 3

            print(f"\n  {category}: {len(unique_results)} mentions")
            if unique_results:
                top = unique_results[0]
                print(f"    Score: {top['score']:.1f}")
                preview = top['text'].replace('\n', ' ')[:150]
                print(f"    \"{preview}...\"")

    # Generate summary
    print("\n\n2. Document Summary:")
    print("-" * 80)

    try:
        summarizer = Summarizer()
        summary = summarizer.summarize(text, method="extractive", max_sentences=8)
        print(summary)

        stats = summarizer.get_statistics()
        print(f"\nCompression: {stats['compression_ratio']:.1%}")

    except Exception as e:
        print(f"[FAILED]: {e}")
        summary = None

    # Extract tables
    print("\n\n3. Table Detection:")
    print("-" * 80)

    try:
        extractor = TableExtractor()
        tables = extractor.extract_tables(text)

        if tables:
            print(f"Found {len(tables)} table(s)")
            for i, table in enumerate(tables[:3], 1):
                print(f"\n  Table {i}:")
                print(f"    Columns: {', '.join(table['headers'][:6])}")
                print(f"    Rows: {len(table['rows'])}")
        else:
            print("No tables detected")

        return {
            'findings': findings,
            'summary': summary,
            'tables': tables
        }

    except Exception as e:
        print(f"Table extraction error: {e}")
        return {
            'findings': findings,
            'summary': summary,
            'tables': []
        }


def generate_final_report(analysis_results):
    """Generate comprehensive analysis report"""

    print("\n\n" + "=" * 80)
    print("FINAL REPORT: MODEL ERROR COMPONENTS IDENTIFIED")
    print("=" * 80)

    if not analysis_results or not analysis_results.get('findings'):
        print("\nNo significant findings")
        return

    findings = analysis_results['findings']

    print("\nIdentified Components (sorted by mentions):")
    print("-" * 80)

    # Sort by number of mentions
    sorted_findings = sorted(
        findings.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )

    for i, (component, results) in enumerate(sorted_findings, 1):
        print(f"\n{i}. {component}")
        print(f"   Mentions: {len(results)}")
        if results:
            print(f"   Max relevance score: {max(r['score'] for r in results):.1f}")
            print(f"   Context: \"{results[0]['text'][:200].replace(chr(10), ' ')}...\"")

    # Summary section
    if analysis_results.get('summary'):
        print("\n\nDocument Summary:")
        print("-" * 80)
        print(analysis_results['summary'][:800])

    # Tables
    if analysis_results.get('tables'):
        print(f"\n\nStructured Data: {len(analysis_results['tables'])} table(s) extracted")

    print("\n" + "=" * 80)
    print("Analysis Complete")
    print("=" * 80)


def main():
    pdf_path = 'tests/753-95.pdf'

    print("\n" + "=" * 80)
    print("COMPREHENSIVE PDF ANALYSIS")
    print("File: 753-95.pdf")
    print("Task: Extract and identify model error components")
    print("=" * 80)
    print()

    # Check file
    if not Path(pdf_path).exists():
        print(f"[FAILED] File not found: {pdf_path}")
        return

    file_size = Path(pdf_path).stat().st_size / (1024 * 1024)
    print(f"File size: {file_size:.1f} MB")

    # Try text extraction first
    method, text = try_text_extraction(pdf_path)

    # If no text, try OCR
    if method == 'ocr_needed':
        method, text = extract_with_ocr(pdf_path, max_pages=15)  # Test with 15 pages

    if text and len(text) > 100:
        # Analyze the text
        analysis = analyze_text_for_model_errors(text)

        # Generate report
        if analysis:
            generate_final_report(analysis)
    else:
        print("\n[FAILED] Could not extract text")
        print("\nTo enable OCR:")
        print("  1. pip install pytesseract Pillow pdf2image")
        print("  2. Install system dependencies:")
        print("     - tesseract-ocr")
        print("     - poppler-utils")


if __name__ == "__main__":
    main()