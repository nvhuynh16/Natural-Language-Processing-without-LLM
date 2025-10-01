"""
Tests for information_retriever module
Following TDD principles: write tests first, then implement
"""

import pytest
from src.information_retriever import InformationRetriever


class TestInformationRetriever:
    """Test suite for InformationRetriever class"""

    @pytest.fixture
    def sample_document(self):
        """Sample document for testing"""
        return """
        Artificial Intelligence (AI) is transforming the world.
        Machine learning is a subset of AI that focuses on learning from data.
        Deep learning uses neural networks with multiple layers.
        Natural language processing helps computers understand human language.
        Computer vision enables machines to interpret visual information.
        AI applications include healthcare, finance, and autonomous vehicles.
        """

    @pytest.fixture
    def multi_paragraph_document(self):
        """Multi-paragraph document for testing"""
        return """
        The history of Python programming language dates back to the late 1980s.
        Guido van Rossum created Python as a successor to the ABC language.
        Python emphasizes code readability and simplicity.

        Python is widely used in web development, data science, and automation.
        Popular frameworks include Django, Flask, and FastAPI.
        Python's extensive library ecosystem makes it versatile.

        The Python community is known for being welcoming and supportive.
        PEP 8 provides style guidelines for Python code.
        Python 3 brought significant improvements over Python 2.
        """

    def test_retriever_initialization(self):
        """Test that InformationRetriever can be initialized"""
        retriever = InformationRetriever()
        assert retriever is not None

    def test_index_document(self, sample_document):
        """Test indexing a document for retrieval"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        assert retriever.is_indexed()
        assert retriever.get_document_length() > 0

    def test_keyword_search(self, sample_document):
        """Test basic keyword search"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        results = retriever.search("machine learning", method="keyword")

        assert len(results) > 0
        assert any("machine learning" in result['text'].lower() for result in results)

    def test_keyword_search_multiple_results(self, sample_document):
        """Test keyword search returning multiple relevant passages"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        results = retriever.search("AI", method="keyword")

        assert len(results) >= 2  # Should find multiple mentions of AI
        # Results should be ranked by relevance
        assert 'score' in results[0]

    def test_search_no_matches(self, sample_document):
        """Test search with no matching results"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        results = retriever.search("quantum physics", method="keyword")

        assert len(results) == 0

    def test_case_insensitive_search(self, sample_document):
        """Test that search is case-insensitive"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        results_lower = retriever.search("artificial intelligence", method="keyword")
        results_upper = retriever.search("ARTIFICIAL INTELLIGENCE", method="keyword")

        assert len(results_lower) == len(results_upper)

    def test_semantic_search(self, sample_document):
        """Test semantic search using embeddings"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        # Query semantically related but not exact match
        results = retriever.search("computers learning from examples", method="semantic")

        assert len(results) > 0
        # Should find machine learning related content
        assert any("learning" in result['text'].lower() for result in results)

    def test_search_with_max_results(self, multi_paragraph_document):
        """Test limiting number of search results"""
        retriever = InformationRetriever()
        retriever.index_document(multi_paragraph_document)

        results = retriever.search("Python", method="keyword", max_results=2)

        assert len(results) <= 2

    def test_search_results_have_required_fields(self, sample_document):
        """Test that search results contain all required fields"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        results = retriever.search("AI", method="keyword")

        assert len(results) > 0
        result = results[0]
        assert 'text' in result
        assert 'score' in result
        assert 'position' in result

    def test_search_results_sorted_by_score(self, sample_document):
        """Test that results are sorted by relevance score"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        results = retriever.search("AI artificial intelligence", method="keyword")

        if len(results) > 1:
            # Scores should be in descending order
            scores = [r['score'] for r in results]
            assert scores == sorted(scores, reverse=True)

    def test_retrieve_context_around_match(self, multi_paragraph_document):
        """Test retrieving context around a match"""
        retriever = InformationRetriever()
        retriever.index_document(multi_paragraph_document)

        results = retriever.search("Guido van Rossum", method="keyword")

        assert len(results) > 0
        # Should include surrounding sentences for context
        result_text = results[0]['text']
        assert len(result_text) > len("Guido van Rossum")

    def test_search_without_indexing(self):
        """Test that search fails gracefully without indexed document"""
        retriever = InformationRetriever()

        with pytest.raises(ValueError, match="No document indexed"):
            retriever.search("test", method="keyword")

    def test_reindex_document(self, sample_document, multi_paragraph_document):
        """Test re-indexing with a different document"""
        retriever = InformationRetriever()

        # Index first document
        retriever.index_document(sample_document)
        results1 = retriever.search("AI", method="keyword")

        # Re-index with different document
        retriever.index_document(multi_paragraph_document)
        results2 = retriever.search("Python", method="keyword")

        assert len(results1) > 0
        assert len(results2) > 0
        # Second search shouldn't find AI-related content
        results3 = retriever.search("AI", method="keyword")
        assert len(results3) == 0

    def test_get_supported_search_methods(self):
        """Test getting list of supported search methods"""
        retriever = InformationRetriever()
        methods = retriever.get_supported_methods()

        assert 'keyword' in methods
        assert 'semantic' in methods

    def test_search_with_invalid_method(self, sample_document):
        """Test search with unsupported method"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        with pytest.raises(ValueError, match="Unsupported search method"):
            retriever.search("test", method="invalid_method")

    def test_extract_answer_to_question(self, sample_document):
        """Test extracting specific answer to a question"""
        retriever = InformationRetriever()
        retriever.index_document(sample_document)

        answer = retriever.answer_question("What is machine learning?")

        assert answer is not None
        assert len(answer) > 0
        # Should contain relevant information
        assert "learning" in answer.lower()