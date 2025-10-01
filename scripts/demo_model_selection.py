"""
Demo: Model Selection for NLP Tasks
Shows how to use different transformer models
"""

from src.document_reader import DocumentReader
from src.information_retriever import InformationRetriever
from src.summarizer import Summarizer
from src.model_config import list_models


def main():
    print("=" * 60)
    print("NLP Document Processing - Model Selection Demo")
    print("=" * 60)
    print()

    # Show available models
    print("Available Models:")
    print("-" * 60)
    list_models('all')

    # Read sample document
    print("\n" + "=" * 60)
    print("Reading sample document...")
    print("=" * 60)
    reader = DocumentReader()
    content = reader.read('data/sample_documents/sample_article.txt')
    print(f"Loaded: {reader.get_metadata()['file_name']}")
    print(f"Size: {reader.get_metadata()['word_count']} words")

    # Information Retrieval - Different Models
    print("\n" + "=" * 60)
    print("Information Retrieval with Different Models")
    print("=" * 60)

    query = "artificial intelligence"

    # Keyword search (no model needed)
    print("\n1. Keyword Search (no ML model):")
    retriever = InformationRetriever()
    retriever.index_document(content)
    results = retriever.search(query, method="keyword", max_results=2)
    for i, result in enumerate(results, 1):
        print(f"   [{i}] Score: {result['score']:.2f}")
        print(f"       {result['text'][:100]}...")

    # Semantic search with different models (requires sentence-transformers)
    print("\n2. Semantic Search:")
    print("   Note: Requires sentence-transformers to be installed")
    print("   Try these models:")
    for model_key in ['minilm', 'mpnet', 'bert-base', 'roberta-base']:
        print(f"   - InformationRetriever(embedding_model='{model_key}')")

    # Text Summarization - Different Models
    print("\n" + "=" * 60)
    print("Text Summarization with Different Models")
    print("=" * 60)

    # Extractive (no model needed)
    print("\n1. Extractive Summarization (no ML model):")
    summarizer = Summarizer()
    summary = summarizer.summarize(content, method="extractive", max_sentences=2)
    print(f"   {summary}")
    stats = summarizer.get_statistics()
    print(f"   Compression: {stats['compression_ratio']:.1%}")

    # Abstractive (requires transformers)
    print("\n2. Abstractive Summarization:")
    print("   Note: Requires transformers + torch to be installed")
    print("   Try these models:")
    for model_key in ['bart-large', 't5-small', 't5-base', 'pegasus-cnn', 'distilbart']:
        print(f"   - Summarizer(summarization_model='{model_key}')")

    # Model Information
    print("\n" + "=" * 60)
    print("Model Information API")
    print("=" * 60)

    print("\nList available models:")
    print(f"Embedding models: {InformationRetriever.list_available_models()[:3]}...")
    print(f"Summarization models: {Summarizer.list_available_models()[:3]}...")

    print("\n" + "=" * 60)
    print("Demo Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Install full dependencies: pip install -r requirements.txt")
    print("2. Try different models with your own documents")
    print("3. Compare model performance for your use case")


if __name__ == "__main__":
    main()