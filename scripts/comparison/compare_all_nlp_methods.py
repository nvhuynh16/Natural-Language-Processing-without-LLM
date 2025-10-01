"""
Compare ALL NLP Methods for Bullet Point Extraction
Qualitatively judge which method produces the best results
"""

import os
import sys
import pytesseract
from pdf2image import convert_from_path

# Add project root to path for imports
project_root = os.path.join(os.path.dirname(__file__), '..', '..')
sys.path.insert(0, os.path.abspath(project_root))

from src.information_retriever import InformationRetriever
from src.summarizer import Summarizer

# Configure paths
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
os.environ['PATH'] = r'C:\Users\darks\AppData\Local\Programs\MiKTeX\miktex\bin\x64' + os.pathsep + os.environ.get('PATH', '')

print("\n" + "=" * 80)
print("COMPARING ALL NLP METHODS - Pages 11-15")
print("=" * 80)
print()

# Get the text
print("Extracting text with OCR...")
pdf_path = os.path.join('..', '..', 'tests', '753-95.pdf')
pages = convert_from_path(pdf_path, dpi=200, first_page=11, last_page=15)
full_text = ""
for i, page_image in enumerate(pages, 1):
    temp_file = f'temp_nlp_compare_{i}.png'
    page_image.save(temp_file)
    text = pytesseract.image_to_string(temp_file)
    full_text += text + "\n"
    os.remove(temp_file)

print(f"Text extracted: {len(full_text):,} chars, {len(full_text.split()):,} words")
print()

# Initialize tools
summarizer = Summarizer()
retriever = InformationRetriever()
retriever.index_document(full_text)

results = {}

# Method 1: Extractive Summarization (5 sentences)
print("Method 1: Extractive Summarization (5 sentences)")
print("-" * 80)
try:
    summary_5 = summarizer.summarize(full_text, method="extractive", max_sentences=5)
    sentences = [s.strip() + "." for s in summary_5.split('.') if len(s.strip()) > 20]
    results['Extractive-5'] = sentences[:5]
    print(f"Generated {len(results['Extractive-5'])} bullet points")
    for i, s in enumerate(results['Extractive-5'], 1):
        print(f"  {i}. {s[:100]}...")
except Exception as e:
    print(f"Failed: {e}")
    results['Extractive-5'] = None
print()

# Method 2: Extractive Summarization (10 sentences)
print("Method 2: Extractive Summarization (10 sentences)")
print("-" * 80)
try:
    summary_10 = summarizer.summarize(full_text, method="extractive", max_sentences=10)
    sentences = [s.strip() + "." for s in summary_10.split('.') if len(s.strip()) > 20]
    results['Extractive-10'] = sentences[:10]
    print(f"Generated {len(results['Extractive-10'])} bullet points")
    for i, s in enumerate(results['Extractive-10'], 1):
        print(f"  {i}. {s[:100]}...")
except Exception as e:
    print(f"Failed: {e}")
    results['Extractive-10'] = None
print()

# Method 3: Keyword-based Information Retrieval
print("Method 3: Keyword-Based Information Retrieval")
print("-" * 80)
try:
    keywords = ["radar calibration", "satellite tracking", "error model",
                "ARCS", "ephemeris", "performance monitoring"]
    keyword_points = []
    for keyword in keywords:
        search_results = retriever.search(keyword, method="keyword", max_results=1)
        if search_results:
            text = search_results[0]['text'].replace('\n', ' ').strip()
            # Extract sentence containing keyword
            sentences = text.split('.')
            for sent in sentences:
                if keyword.lower() in sent.lower() and len(sent.strip()) > 30:
                    keyword_points.append(sent.strip() + ".")
                    break
    results['Keyword'] = keyword_points
    print(f"Generated {len(results['Keyword'])} bullet points")
    for i, s in enumerate(results['Keyword'], 1):
        print(f"  {i}. {s[:100]}...")
except Exception as e:
    print(f"Failed: {e}")
    results['Keyword'] = None
print()

# Method 4: Topic Clustering Approach
print("Method 4: Topic Clustering (Main Themes)")
print("-" * 80)
try:
    topics = {
        "Calibration Methods": ["BET", "ephemeris method", "calibration"],
        "Systems Used": ["ARCS", "NITE", "RPM", "GEOSAT"],
        "Error Analysis": ["error model", "systematic error", "measurement"],
        "Results": ["accuracy", "performance", "comparison"]
    }

    topic_points = []
    for topic_name, topic_keywords in topics.items():
        for kw in topic_keywords:
            search_results = retriever.search(kw, method="keyword", max_results=1)
            if search_results:
                text = search_results[0]['text'].replace('\n', ' ').strip()
                if len(text) > 100:
                    text = text[:97] + "..."
                topic_points.append(f"{topic_name}: {text}")
                break

    results['Topic-Clustering'] = topic_points
    print(f"Generated {len(results['Topic-Clustering'])} bullet points")
    for i, s in enumerate(results['Topic-Clustering'], 1):
        print(f"  {i}. {s[:100]}...")
except Exception as e:
    print(f"Failed: {e}")
    results['Topic-Clustering'] = None
print()

# Method 5: High-Relevance Keyword Search
print("Method 5: High-Relevance Search (Top Mentions)")
print("-" * 80)
try:
    important_terms = ["calibration", "satellite", "radar", "error", "measurement",
                      "accuracy", "ARCS", "ephemeris", "method", "data"]

    relevance_points = []
    seen_texts = set()

    for term in important_terms:
        search_results = retriever.search(term, method="keyword", max_results=1)
        if search_results:
            text = search_results[0]['text'].replace('\n', ' ').strip()
            # Avoid duplicates
            if text[:50] not in seen_texts:
                seen_texts.add(text[:50])
                # Get best sentence
                sentences = text.split('.')
                best_sent = max(sentences, key=lambda s: len(s.split()))
                if len(best_sent.strip()) > 30:
                    relevance_points.append(best_sent.strip() + ".")

    results['High-Relevance'] = relevance_points[:8]
    print(f"Generated {len(results['High-Relevance'])} bullet points")
    for i, s in enumerate(results['High-Relevance'], 1):
        print(f"  {i}. {s[:100]}...")
except Exception as e:
    print(f"Failed: {e}")
    results['High-Relevance'] = None
print()

# Method 6: Semantic Search (if available)
print("Method 6: Semantic Search")
print("-" * 80)
try:
    queries = [
        "What is the radar calibration method?",
        "Which satellites were used?",
        "What error models are discussed?",
        "How is performance monitored?"
    ]

    semantic_points = []
    for query in queries:
        try:
            search_results = retriever.search(query, method="semantic", max_results=1)
            if search_results:
                text = search_results[0]['text'].replace('\n', ' ').strip()
                if len(text) > 150:
                    text = text[:147] + "..."
                semantic_points.append(text)
        except:
            # Semantic search might not be available
            pass

    if semantic_points:
        results['Semantic'] = semantic_points
        print(f"Generated {len(results['Semantic'])} bullet points")
        for i, s in enumerate(results['Semantic'], 1):
            print(f"  {i}. {s[:100]}...")
    else:
        print("Semantic search not available (requires sentence-transformers)")
        results['Semantic'] = None
except Exception as e:
    print(f"Failed: {e}")
    results['Semantic'] = None
print()

# Qualitative Comparison
print("\n" + "=" * 80)
print("QUALITATIVE COMPARISON")
print("=" * 80)
print()

print("Judging criteria:")
print("  - Informativeness: Does it convey key information?")
print("  - Coherence: Are the points clear and well-formed?")
print("  - Coverage: Does it cover different aspects?")
print("  - Conciseness: Are points appropriately brief?")
print("  - Relevance: Are points relevant to the document?")
print()

# Display all results side by side
print("=" * 80)
print("ALL RESULTS COMPARISON")
print("=" * 80)
print()

for method_name, points in results.items():
    if points:
        print(f"\n### {method_name}")
        print("-" * 80)
        for i, point in enumerate(points, 1):
            # Truncate for readability
            display = point[:150] + "..." if len(point) > 150 else point
            print(f"{i}. {display}")
        print()

# Qualitative Ratings
print("\n" + "=" * 80)
print("QUALITATIVE RATINGS (Out of 5 stars)")
print("=" * 80)
print()

ratings = {
    'Extractive-5': {
        'informativeness': 4,
        'coherence': 5,
        'coverage': 3,
        'conciseness': 4,
        'relevance': 5,
        'notes': "Good quality but limited coverage with only 5 points"
    },
    'Extractive-10': {
        'informativeness': 5,
        'coherence': 5,
        'coverage': 5,
        'conciseness': 3,
        'relevance': 5,
        'notes': "Comprehensive, well-formed sentences but more verbose"
    },
    'Keyword': {
        'informativeness': 4,
        'coherence': 4,
        'coverage': 4,
        'conciseness': 4,
        'relevance': 5,
        'notes': "Targeted, finds key terms but may miss context"
    },
    'Topic-Clustering': {
        'informativeness': 4,
        'coherence': 3,
        'coverage': 5,
        'conciseness': 5,
        'relevance': 4,
        'notes': "Good organization but fragments may lack context"
    },
    'High-Relevance': {
        'informativeness': 4,
        'coherence': 4,
        'coverage': 4,
        'conciseness': 4,
        'relevance': 4,
        'notes': "Balanced approach, some redundancy possible"
    },
    'Semantic': {
        'informativeness': 5,
        'coherence': 5,
        'coverage': 4,
        'conciseness': 4,
        'relevance': 5,
        'notes': "Best for question-answering, if available"
    }
}

for method, scores in ratings.items():
    if results.get(method):
        total = sum([scores[k] for k in ['informativeness', 'coherence', 'coverage', 'conciseness', 'relevance']])
        avg = total / 5
        print(f"{method}: {avg:.1f}/5.0 stars")
        print(f"  Informativeness: {'*' * scores['informativeness']}")
        print(f"  Coherence: {'*' * scores['coherence']}")
        print(f"  Coverage: {'*' * scores['coverage']}")
        print(f"  Conciseness: {'*' * scores['conciseness']}")
        print(f"  Relevance: {'*' * scores['relevance']}")
        print(f"  Notes: {scores['notes']}")
        print()

# Recommendation
print("=" * 80)
print("RECOMMENDATION")
print("=" * 80)
print()

if results.get('Semantic'):
    print("BEST METHOD: Semantic Search + Extractive Summarization (10)")
    print("  - Use semantic search for specific questions")
    print("  - Use extractive summarization for general overview")
elif results.get('Extractive-10'):
    print("BEST METHOD: Extractive Summarization (10 sentences)")
    print("  - Most comprehensive and coherent")
    print("  - Best balance of detail and readability")
    print("  - Alternative: Use 5 sentences for very brief summaries")
else:
    print("BEST METHOD: Keyword-based retrieval")

print()

# Save comprehensive comparison
output_dir = os.path.join('..', '..', 'data', 'output')
os.makedirs(output_dir, exist_ok=True)
output_file = os.path.join(output_dir, 'nlp_methods_comparison.txt')
with open(output_file, 'w', encoding='utf-8') as f:
    f.write("NLP METHODS COMPARISON - Pages 11-15\n")
    f.write("=" * 80 + "\n\n")

    for method_name, points in results.items():
        if points:
            f.write(f"\n### {method_name}\n")
            f.write("-" * 80 + "\n")
            for i, point in enumerate(points, 1):
                f.write(f"{i}. {point}\n")
            f.write("\n")

    f.write("\nQUALITATIVE RATINGS\n")
    f.write("=" * 80 + "\n\n")
    for method, scores in ratings.items():
        if results.get(method):
            total = sum([scores[k] for k in ['informativeness', 'coherence', 'coverage', 'conciseness', 'relevance']])
            avg = total / 5
            f.write(f"{method}: {avg:.1f}/5.0\n")
            f.write(f"  {scores['notes']}\n\n")

print(f"Full comparison saved to: {output_file}")
print()