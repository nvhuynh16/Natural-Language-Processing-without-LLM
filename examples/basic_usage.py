"""
Basic Usage Examples for Document Analyzer
==========================================

This script demonstrates the core functionality of the Document Analyzer library.

Run this script after installing the library:
    python examples/basic_usage.py
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.document_analyzer import DocumentAnalyzer


def example_1_load_text():
    """Example 1: Load and analyze text string."""
    print("=" * 80)
    print("Example 1: Loading Text from String")
    print("=" * 80)

    # Sample text
    text = """
    Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast
    to the natural intelligence displayed by humans and animals. Leading AI textbooks
    define the field as the study of "intelligent agents": any device that perceives
    its environment and takes actions that maximize its chance of successfully achieving
    its goals.

    Machine learning is a subset of artificial intelligence that provides systems the
    ability to automatically learn and improve from experience without being explicitly
    programmed. Machine learning focuses on the development of computer programs that
    can access data and use it learn for themselves.
    """

    # Initialize analyzer
    analyzer = DocumentAnalyzer()

    # Load text
    analyzer.load_text(text)

    # Get statistics
    stats = analyzer.get_statistics()
    print(f"\nDocument Statistics:")
    print(f"  Characters: {stats['char_count']:,}")
    print(f"  Words: {stats['word_count']:,}")
    print(f"  Sentences: {stats['sentence_count']}")
    print(f"  Avg word length: {stats['avg_word_length']:.2f}")

    # Search
    print(f"\nSearch results for 'intelligence':")
    results = analyzer.search("intelligence", method="keyword", max_results=2)
    for i, r in enumerate(results, 1):
        print(f"  {i}. [Score: {r['score']:.3f}] {r['text'][:100]}...")

    print()


def example_2_summarize():
    """Example 2: Summarize a longer document."""
    print("=" * 80)
    print("Example 2: Document Summarization")
    print("=" * 80)

    text = """
    Climate change refers to long-term shifts in temperatures and weather patterns.
    These shifts may be natural, such as through variations in the solar cycle. But
    since the 1800s, human activities have been the main driver of climate change,
    primarily due to burning fossil fuels like coal, oil and gas.

    Burning fossil fuels generates greenhouse gas emissions that act like a blanket
    wrapped around the Earth, trapping the sun's heat and raising temperatures. The
    greenhouse gases that are causing climate change include carbon dioxide and methane.
    These come from using gasoline for driving a car or coal for heating a building, for
    example. Clearing land and cutting down forests can also release carbon dioxide.

    Climate change is now affecting every country on every continent. It is disrupting
    national economies and affecting lives. Weather patterns are changing, sea levels
    are rising, and weather events are becoming more extreme. Although greenhouse gas
    emissions are projected to fall over the next decade, they will not fall fast enough
    to limit global warming to 1.5°C relative to pre-industrial levels.

    The Paris Agreement, adopted in 2015, aims to strengthen the global response to the
    threat of climate change by keeping a global temperature rise this century well below
    2 degrees Celsius above pre-industrial levels. The agreement also aims to strengthen
    the ability of countries to deal with the impacts of climate change.
    """

    analyzer = DocumentAnalyzer()
    analyzer.load_text(text)

    # Extractive summary
    print("\nExtractive Summary (3 sentences):")
    summary = analyzer.summarize(method="extractive", max_sentences=3)
    print(summary)

    print()


def example_3_pdf_processing():
    """Example 3: Process PDF with OCR."""
    print("=" * 80)
    print("Example 3: PDF Processing with OCR")
    print("=" * 80)

    # Check if test PDF exists
    pdf_path = "tests/753-95.pdf"

    if not os.path.exists(pdf_path):
        print(f"\n[WARNING] Test PDF not found: {pdf_path}")
        print("This example requires a PDF file to demonstrate OCR functionality.")
        print()
        return

    analyzer = DocumentAnalyzer()

    # Load PDF pages 11-15 with OCR
    print(f"\nLoading pages 11-15 from {pdf_path}...")
    status, text = analyzer.load_from_pdf(
        pdf_path,
        use_ocr=True,
        dpi=200,
        first_page=11,
        last_page=15
    )

    print(f"Status: {status}")

    # Get stats
    stats = analyzer.get_statistics()
    print(f"\nExtracted {stats['word_count']:,} words from 5 pages")

    # Get page range from metadata
    if 'page_range' in analyzer.document_metadata:
        print(f"Pages processed: {analyzer.document_metadata['page_range']}")

    # Summarize
    print("\nGenerating summary of extracted pages...")
    summary = analyzer.summarize(method="extractive", max_sentences=3)
    print(f"\nSummary:")
    print(summary[:300] + "..." if len(summary) > 300 else summary)

    # Search
    print("\nSearching for 'calibration'...")
    results = analyzer.search("calibration", method="keyword", max_results=2)
    for i, r in enumerate(results, 1):
        print(f"  {i}. [Score: {r['score']:.3f}]")
        print(f"      {r['text'][:150]}...")

    print()


def example_4_advanced_search():
    """Example 4: Advanced search with multiple queries."""
    print("=" * 80)
    print("Example 4: Advanced Information Retrieval")
    print("=" * 80)

    text = """
    Python is a high-level, interpreted programming language with dynamic semantics.
    Its high-level built-in data structures, combined with dynamic typing and dynamic
    binding, make it very attractive for Rapid Application Development.

    Python's simple, easy-to-learn syntax emphasizes readability and therefore reduces
    the cost of program maintenance. Python supports modules and packages, which
    encourages program modularity and code reuse. The Python interpreter and the
    extensive standard library are available in source or binary form without charge
    for all major platforms.

    JavaScript is the programming language of the Web. It is the world's most popular
    programming language. JavaScript allows you to add interactivity to web pages,
    create web and mobile apps, build web servers, and even create games.

    Java is a widely-used programming language for coding web applications. It has been
    a popular choice among developers for over two decades, with millions of Java
    applications in use today. Java is a multi-platform, object-oriented, and
    network-centric language that can be used as a platform in itself.
    """

    analyzer = DocumentAnalyzer()
    analyzer.load_text(text)

    # Multiple queries
    queries = [
        "web development",
        "programming language features",
        "application development"
    ]

    for query in queries:
        print(f"\nQuery: '{query}'")
        results = analyzer.search(query, method="keyword", max_results=1)
        if results:
            r = results[0]
            print(f"  Best match [Score: {r['score']:.3f}]:")
            print(f"  {r['text'][:120]}...")

    print()


def main():
    """Run all examples."""
    print("\n")
    print("=" * 80)
    print(" " * 20 + "DOCUMENT ANALYZER - USAGE EXAMPLES")
    print("=" * 80)
    print("\n")

    examples = [
        ("Basic Text Loading", example_1_load_text),
        ("Document Summarization", example_2_summarize),
        ("PDF Processing with OCR", example_3_pdf_processing),
        ("Advanced Search", example_4_advanced_search),
    ]

    for title, example_func in examples:
        try:
            example_func()
        except Exception as e:
            print(f"[ERROR] Example failed: {e}\n")
            import traceback
            traceback.print_exc()
            print()

    print("=" * 80)
    print("All examples completed!")
    print("=" * 80)
    print()
    print("Next steps:")
    print("  1. Try modifying these examples with your own documents")
    print("  2. Check the full API documentation in README.md")
    print("  3. Explore advanced features like semantic search")
    print()


if __name__ == "__main__":
    main()
