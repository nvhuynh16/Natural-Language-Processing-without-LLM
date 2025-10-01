"""
Simple PDF Analysis using PyPDF2
Extract text and analyze model error components
"""

import PyPDF2
from pathlib import Path
import time
from src.information_retriever import InformationRetriever
from src.summarizer import Summarizer
from src.table_extractor import TableExtractor


def extract_text_pypdf2(pdf_path):
    """Extract text using PyPDF2"""
    print("=" * 80)
    print("Extracting Text from PDF using PyPDF2")
    print("=" * 80)

    start_time = time.time()
    text = ""

    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            num_pages = len(pdf_reader.pages)

            print(f"File: {pdf_path}")
            print(f"Pages: {num_pages}")
            print(f"Processing...")

            for page_num, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

                if (page_num + 1) % 10 == 0:
                    print(f"  Processed {page_num + 1}/{num_pages} pages...")

        elapsed = time.time() - start_time

        print(f"\n[SUCCESS]")
        print(f"Time: {elapsed:.2f}s")
        print(f"Characters extracted: {len(text):,}")
        print(f"Words: {len(text.split()):,}")
        print(f"Lines: {len(text.splitlines()):,}")

        print(f"\nFirst 500 characters:")
        print("-" * 80)
        print(text[:500])
        print("...")

        return text

    except Exception as e:
        print(f"[FAILED]: {e}")
        return None


def analyze_model_error_components(text):
    """Analyze text to find model error components"""

    print("\n" + "=" * 80)
    print("NLP Analysis: Model Error Components")
    print("=" * 80)

    if not text or len(text) < 100:
        print("[FAILED] Insufficient text")
        return None

    # Index document
    print("\n1. Indexing document...")
    retriever = InformationRetriever()
    retriever.index_document(text)
    print(f"   Indexed {len(text.split())} words")

    # Search for model error related terms
    print("\n2. Searching for Model Error Components:")
    print("-" * 80)

    queries = [
        "model error",
        "bias",
        "variance",
        "error decomposition",
        "prediction error",
        "estimation error",
        "approximation error",
        "optimization error",
        "generalization error"
    ]

    all_findings = {}

    for query in queries:
        results = retriever.search(query, method="keyword", max_results=5)
        if results:
            all_findings[query] = results
            print(f"\n  '{query}': {len(results)} mentions")
            # Show top result
            if results:
                top = results[0]
                print(f"    Top match (score {top['score']:.1f}):")
                print(f"    \"{top['text'][:200]}...\"")

    # Summarize
    print("\n\n3. Document Summary (Extractive):")
    print("-" * 80)

    try:
        summarizer = Summarizer()
        summary = summarizer.summarize(text, method="extractive", max_sentences=10)
        print(summary)

        stats = summarizer.get_statistics()
        print(f"\nCompression: {stats['compression_ratio']:.1%}")

    except Exception as e:
        print(f"[FAILED] Summarization: {e}")
        summary = None

    # Extract tables
    print("\n\n4. Table Detection:")
    print("-" * 80)

    try:
        extractor = TableExtractor()
        tables = extractor.extract_tables(text)

        if tables:
            print(f"Found {len(tables)} table(s)\n")
            for i, table in enumerate(tables[:5], 1):
                print(f"Table {i}:")
                print(f"  Columns ({len(table['headers'])}): {', '.join(table['headers'][:8])}")
                print(f"  Rows: {len(table['rows'])}")

                # Show sample data
                if table['rows']:
                    print(f"  Sample:")
                    for row in table['rows'][:2]:
                        print(f"    {str(row[:5])[:80]}")
                print()
        else:
            print("No tables detected")

    except Exception as e:
        print(f"[FAILED] Table extraction: {e}")
        tables = []

    return {
        'findings': all_findings,
        'summary': summary,
        'tables': tables
    }


def generate_report(findings, text):
    """Generate analysis report"""

    print("\n" + "=" * 80)
    print("ANALYSIS REPORT: Model Error Components")
    print("=" * 80)

    # List identified error components
    print("\nIdentified Model Error Components:")
    print("-" * 80)

    if findings and findings.get('findings'):
        components = findings['findings']

        # Sort by number of mentions
        sorted_components = sorted(
            components.items(),
            key=lambda x: len(x[1]),
            reverse=True
        )

        for component, results in sorted_components:
            if results:
                print(f"\n{component.upper()}:")
                print(f"  Mentions: {len(results)}")
                print(f"  Top reference:")
                print(f"  \"{results[0]['text'][:250]}...\"")

    # Extract key insights
    print("\n\nKey Insights:")
    print("-" * 80)

    if findings and findings.get('summary'):
        print(findings['summary'][:1000])

    # Tables summary
    if findings and findings.get('tables'):
        print(f"\n\nStructured Data:")
        print(f"  Extracted {len(findings['tables'])} table(s)")
        print(f"  These may contain quantitative error analysis")

    print("\n" + "=" * 80)


def main():
    pdf_path = 'tests/753-95.pdf'

    print("\n" + "=" * 80)
    print("PDF ANALYSIS: Model Error Components")
    print(f"File: {pdf_path}")
    print("=" * 80)
    print()

    # Check file exists
    if not Path(pdf_path).exists():
        print(f"[FAILED] File not found: {pdf_path}")
        return

    # Extract text
    text = extract_text_pypdf2(pdf_path)

    if not text or len(text) < 100:
        print("\n[FAILED] Could not extract text")
        print("This may be a scanned PDF that requires OCR")
        return

    # Analyze
    findings = analyze_model_error_components(text)

    # Generate report
    if findings:
        generate_report(findings, text)

    print("\nAnalysis complete!")


if __name__ == "__main__":
    main()