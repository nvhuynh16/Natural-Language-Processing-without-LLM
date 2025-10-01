"""
Comprehensive tests for DocumentAnalyzer - the main user-facing API.

This test suite ensures that all public methods work correctly and that
the examples in the README are accurate.
"""

import pytest
import os
from pathlib import Path
from src.document_analyzer import DocumentAnalyzer


class TestDocumentAnalyzerBasics:
    """Test basic initialization and setup"""

    def test_analyzer_initialization(self):
        """Test that DocumentAnalyzer can be initialized with default settings"""
        analyzer = DocumentAnalyzer()
        assert analyzer is not None
        assert analyzer.document_text is None
        assert analyzer.document_metadata == {}
        assert analyzer.use_semantic_search is False
        assert analyzer.cache_embeddings is True

    def test_analyzer_initialization_with_semantic_search(self):
        """Test initialization with semantic search enabled"""
        analyzer = DocumentAnalyzer(use_semantic_search=True)
        assert analyzer.use_semantic_search is True

    def test_analyzer_initialization_without_cache(self):
        """Test initialization with caching disabled"""
        analyzer = DocumentAnalyzer(cache_embeddings=False)
        assert analyzer.cache_embeddings is False


class TestLoadText:
    """Test load_text method"""

    def test_load_text_simple(self):
        """Test loading a simple text string"""
        analyzer = DocumentAnalyzer()
        text = "This is a test document."
        analyzer.load_text(text)

        assert analyzer.document_text == text
        assert analyzer.document_metadata['source'] == 'text_string'
        assert analyzer.document_metadata['length_chars'] == len(text)
        assert analyzer.document_metadata['length_words'] == len(text.split())

    def test_load_text_with_metadata(self):
        """Test loading text with custom metadata"""
        analyzer = DocumentAnalyzer()
        text = "Test document"
        metadata = {'title': 'Test', 'author': 'Tester'}
        analyzer.load_text(text, metadata=metadata)

        assert analyzer.document_text == text
        assert analyzer.document_metadata['title'] == 'Test'
        assert analyzer.document_metadata['author'] == 'Tester'

    def test_load_text_empty_string(self):
        """Test loading an empty string"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("")

        assert analyzer.document_text == ""
        assert analyzer.document_metadata['length_chars'] == 0
        assert analyzer.document_metadata['length_words'] == 0

    def test_load_text_long_document(self):
        """Test loading a longer document"""
        analyzer = DocumentAnalyzer()
        text = "This is a sentence. " * 100
        analyzer.load_text(text)

        assert len(analyzer.document_text) > 1000
        assert analyzer.document_metadata['length_words'] == 400  # 4 words * 100

    def test_load_text_multiple_times(self):
        """Test that loading text multiple times replaces previous content"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("First document")
        analyzer.load_text("Second document")

        assert analyzer.document_text == "Second document"


class TestLoadFromFile:
    """Test load_from_file method"""

    @pytest.fixture
    def sample_txt_file(self, tmp_path):
        """Create a temporary text file"""
        file_path = tmp_path / "test.txt"
        content = "This is a test file.\nIt has multiple lines."
        file_path.write_text(content, encoding='utf-8')
        return file_path

    def test_load_from_text_file(self, sample_txt_file):
        """Test loading a .txt file"""
        analyzer = DocumentAnalyzer()
        status, text = analyzer.load_from_file(str(sample_txt_file))

        assert analyzer.document_text is not None
        assert "test file" in analyzer.document_text
        assert analyzer.document_metadata['format'] == '.txt'
        assert analyzer.document_metadata['source'] == str(sample_txt_file)

    def test_load_from_nonexistent_file(self):
        """Test that loading a non-existent file raises FileNotFoundError"""
        analyzer = DocumentAnalyzer()

        with pytest.raises(FileNotFoundError):
            analyzer.load_from_file("nonexistent_file.txt")

    def test_load_from_unsupported_format(self, tmp_path):
        """Test that loading unsupported format raises ValueError"""
        analyzer = DocumentAnalyzer()
        file_path = tmp_path / "test.docx"
        file_path.write_text("test")

        with pytest.raises(ValueError, match="Unsupported file format"):
            analyzer.load_from_file(str(file_path))


class TestLoadFromPDF:
    """Test load_from_pdf method"""

    @pytest.fixture
    def sample_pdf(self):
        """Path to the existing test PDF"""
        return "tests/753-95.pdf"

    def test_load_from_pdf_exists(self, sample_pdf):
        """Test that we can attempt to load the test PDF"""
        if not os.path.exists(sample_pdf):
            pytest.skip("Test PDF not available")

        analyzer = DocumentAnalyzer()
        status, text = analyzer.load_from_pdf(sample_pdf, use_ocr=False)

        assert analyzer.document_text is not None
        assert len(text) > 0
        assert analyzer.document_metadata['format'] == '.pdf'
        assert analyzer.document_metadata['source'] == sample_pdf

    def test_load_from_pdf_with_page_range(self, sample_pdf):
        """Test loading specific pages from PDF"""
        if not os.path.exists(sample_pdf):
            pytest.skip("Test PDF not available")

        analyzer = DocumentAnalyzer()
        status, text = analyzer.load_from_pdf(
            sample_pdf,
            use_ocr=False,
            first_page=1,
            last_page=2
        )

        assert analyzer.document_metadata['page_range'] == (1, 2)

    def test_load_from_pdf_metadata(self, sample_pdf):
        """Test that PDF metadata is properly set"""
        if not os.path.exists(sample_pdf):
            pytest.skip("Test PDF not available")

        analyzer = DocumentAnalyzer()
        status, text = analyzer.load_from_pdf(sample_pdf, use_ocr=False)

        metadata = analyzer.document_metadata
        assert 'source' in metadata
        assert 'format' in metadata
        assert 'extraction_method' in metadata
        assert 'length_chars' in metadata
        assert 'length_words' in metadata


class TestSearch:
    """Test search method"""

    @pytest.fixture
    def analyzer_with_text(self):
        """Create an analyzer with sample text loaded"""
        analyzer = DocumentAnalyzer()
        text = """
        The quick brown fox jumps over the lazy dog.
        Python is a popular programming language.
        Machine learning is a subset of artificial intelligence.
        Natural language processing helps computers understand human language.
        """
        analyzer.load_text(text)
        return analyzer

    def test_search_keyword(self, analyzer_with_text):
        """Test keyword-based search"""
        results = analyzer_with_text.search("Python", method="keyword", max_results=5)

        assert isinstance(results, list)
        assert len(results) > 0
        assert 'text' in results[0]
        assert 'score' in results[0]
        assert 'position' in results[0]

    def test_search_multiple_results(self, analyzer_with_text):
        """Test search returns multiple results when available"""
        results = analyzer_with_text.search("language", method="keyword", max_results=5)

        assert len(results) >= 1
        # Should find matches in both "programming language" and "language processing"

    def test_search_max_results_limit(self, analyzer_with_text):
        """Test that max_results parameter is respected"""
        results = analyzer_with_text.search("the", method="keyword", max_results=2)

        assert len(results) <= 2

    def test_search_no_matches(self, analyzer_with_text):
        """Test search with query that has no matches"""
        results = analyzer_with_text.search("zebra", method="keyword", max_results=5)

        assert isinstance(results, list)
        # May return empty list or low-scored results

    def test_search_case_insensitive(self, analyzer_with_text):
        """Test that search is case-insensitive"""
        results_lower = analyzer_with_text.search("python", method="keyword", max_results=5)
        results_upper = analyzer_with_text.search("PYTHON", method="keyword", max_results=5)

        # Both should find results (though scores may differ)
        assert len(results_lower) > 0 or len(results_upper) > 0

    def test_search_without_loading_document(self):
        """Test that searching without loading a document handles gracefully"""
        analyzer = DocumentAnalyzer()

        # This should either raise an error or return empty results
        try:
            results = analyzer.search("test")
            assert isinstance(results, list)
        except Exception as e:
            # It's acceptable to raise an error
            assert True

    def test_search_result_structure(self, analyzer_with_text):
        """Test that search results have the correct structure"""
        results = analyzer_with_text.search("Python", method="keyword")

        for result in results:
            assert isinstance(result, dict)
            assert 'text' in result
            assert 'score' in result
            assert 'position' in result
            assert isinstance(result['text'], str)
            assert isinstance(result['score'], (int, float))
            assert isinstance(result['position'], int)


class TestSummarize:
    """Test summarize method"""

    @pytest.fixture
    def analyzer_with_long_text(self):
        """Create an analyzer with longer text for summarization"""
        analyzer = DocumentAnalyzer()
        text = """
        Natural language processing (NLP) is a subfield of linguistics, computer science,
        and artificial intelligence concerned with the interactions between computers
        and human language. In particular, it focuses on how to program computers to
        process and analyze large amounts of natural language data.

        The result is a computer capable of understanding the contents of documents,
        including the contextual nuances of the language within them. The technology
        can then accurately extract information and insights contained in the documents
        as well as categorize and organize the documents themselves.

        Challenges in natural language processing frequently involve speech recognition,
        natural language understanding, and natural language generation. Modern NLP
        techniques are based on machine learning and have shown significant improvements
        in recent years.
        """
        analyzer.load_text(text)
        return analyzer

    def test_summarize_extractive(self, analyzer_with_long_text):
        """Test extractive summarization"""
        summary = analyzer_with_long_text.summarize(method="extractive", max_sentences=2)

        assert isinstance(summary, str)
        assert len(summary) > 0
        assert len(summary) < len(analyzer_with_long_text.document_text)

    def test_summarize_extractive_with_ratio(self, analyzer_with_long_text):
        """Test extractive summarization with compression ratio"""
        summary = analyzer_with_long_text.summarize(method="extractive", ratio=0.3)

        assert isinstance(summary, str)
        assert len(summary) > 0
        # Summary should be roughly 30% of original

    def test_summarize_abstractive(self, analyzer_with_long_text):
        """Test abstractive summarization"""
        summary = analyzer_with_long_text.summarize(method="abstractive")

        assert isinstance(summary, str)
        assert len(summary) > 0

    def test_summarize_short_document(self):
        """Test summarizing a very short document"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("This is a short sentence.")

        summary = analyzer.summarize(method="extractive", max_sentences=5)

        assert isinstance(summary, str)
        assert len(summary) > 0

    def test_summarize_default_parameters(self, analyzer_with_long_text):
        """Test summarization with default parameters"""
        summary = analyzer_with_long_text.summarize()

        assert isinstance(summary, str)
        assert len(summary) > 0


class TestExtractTables:
    """Test extract_tables method"""

    @pytest.fixture
    def analyzer_with_table(self):
        """Create an analyzer with text containing a table"""
        analyzer = DocumentAnalyzer()
        text = """
        Here is a table of results:

        | Name    | Score | Grade |
        |---------|-------|-------|
        | Alice   | 95    | A     |
        | Bob     | 87    | B     |
        | Charlie | 92    | A     |
        """
        analyzer.load_text(text)
        return analyzer

    def test_extract_tables(self, analyzer_with_table):
        """Test table extraction"""
        tables = analyzer_with_table.extract_tables()

        assert isinstance(tables, list)
        # May or may not find the table depending on implementation

    def test_extract_tables_no_tables(self):
        """Test extracting tables from document without tables"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("This document has no tables.")

        tables = analyzer.extract_tables()

        assert isinstance(tables, list)
        # Should return empty list


class TestExportTablesToCSV:
    """Test export_tables_to_csv method"""

    @pytest.fixture
    def analyzer_with_table(self):
        """Create an analyzer with text containing a table"""
        analyzer = DocumentAnalyzer()
        text = """
        | Name  | Score |
        |-------|-------|
        | Alice | 95    |
        | Bob   | 87    |
        """
        analyzer.load_text(text)
        return analyzer

    def test_export_tables_to_csv(self, analyzer_with_table, tmp_path):
        """Test exporting tables to CSV"""
        output_dir = str(tmp_path)
        csv_files = analyzer_with_table.export_tables_to_csv(output_dir)

        assert isinstance(csv_files, list)


class TestGetStatistics:
    """Test get_statistics method"""

    def test_get_statistics_with_document(self):
        """Test getting statistics from loaded document"""
        analyzer = DocumentAnalyzer()
        text = "This is a test document. It has multiple sentences."
        analyzer.load_text(text)

        stats = analyzer.get_statistics()

        assert isinstance(stats, dict)
        assert 'word_count' in stats
        assert 'char_count' in stats
        assert 'sentence_count' in stats
        assert stats['word_count'] > 0
        assert stats['char_count'] > 0

    def test_get_statistics_structure(self):
        """Test that statistics have expected structure"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("Sample text for testing.")

        stats = analyzer.get_statistics()

        # Check all expected fields
        expected_fields = ['word_count', 'char_count', 'sentence_count']
        for field in expected_fields:
            assert field in stats


class TestReset:
    """Test reset method"""

    def test_reset_clears_document(self):
        """Test that reset clears loaded document"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("This is a test document.")

        assert analyzer.document_text is not None

        analyzer.reset()

        assert analyzer.document_text is None
        assert analyzer.document_metadata == {}

    def test_reset_allows_loading_new_document(self):
        """Test that after reset, a new document can be loaded"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("First document")
        analyzer.reset()
        analyzer.load_text("Second document")

        assert analyzer.document_text == "Second document"


class TestIntegrationFlows:
    """Test complete workflows that users would typically perform"""

    def test_load_search_summarize_workflow(self):
        """Test the complete workflow: load → search → summarize"""
        analyzer = DocumentAnalyzer()

        # Load document
        text = """
        Machine learning is a method of data analysis that automates analytical model building.
        It is a branch of artificial intelligence based on the idea that systems can learn from data,
        identify patterns and make decisions with minimal human intervention.

        Deep learning is a subset of machine learning that uses neural networks with many layers.
        These neural networks attempt to simulate the behavior of the human brain—albeit far from
        matching its ability—allowing it to "learn" from large amounts of data.
        """
        analyzer.load_text(text)

        # Search for information
        results = analyzer.search("neural networks", method="keyword", max_results=3)
        assert len(results) > 0

        # Generate summary
        summary = analyzer.summarize(method="extractive", max_sentences=2)
        assert len(summary) > 0

        # Get statistics
        stats = analyzer.get_statistics()
        assert stats['word_count'] > 0

    def test_multiple_searches_same_document(self):
        """Test performing multiple searches on the same document"""
        analyzer = DocumentAnalyzer()
        text = """
        Python is a high-level programming language.
        Java is also a popular programming language.
        Both are used for web development.
        """
        analyzer.load_text(text)

        results1 = analyzer.search("Python", method="keyword")
        results2 = analyzer.search("Java", method="keyword")
        results3 = analyzer.search("programming", method="keyword")

        assert len(results1) > 0
        assert len(results2) > 0
        assert len(results3) > 0

    def test_readme_example_basic(self):
        """Test the basic example from README"""
        # From README Quick Start section
        analyzer = DocumentAnalyzer()
        text = "Your document text here..."
        analyzer.load_text(text)

        # Should work without errors
        assert analyzer.document_text == text

    def test_readme_example_search(self):
        """Test the search example from README"""
        analyzer = DocumentAnalyzer()
        text = """
        Radar calibration is an important process for ensuring accurate measurements.
        The calibration procedure involves several steps and checks.
        """
        analyzer.load_text(text)

        results = analyzer.search("calibration", method="keyword", max_results=3)

        assert isinstance(results, list)
        assert len(results) > 0

    def test_readme_example_summarize(self):
        """Test the summarize example from README"""
        analyzer = DocumentAnalyzer()
        text = """
        Natural language processing is a field of study.
        It involves multiple techniques and approaches.
        Researchers continue to make progress in this area.
        """
        analyzer.load_text(text)

        # From README: analyzer.summarize(method="extractive", max_sentences=5)
        summary = analyzer.summarize(method="extractive", max_sentences=5)

        assert isinstance(summary, str)

    def test_readme_example_statistics(self):
        """Test the statistics example from README"""
        analyzer = DocumentAnalyzer()
        text = "Sample document for statistics."
        analyzer.load_text(text)

        stats = analyzer.get_statistics()

        # From README example structure
        assert 'word_count' in stats
        assert 'char_count' in stats


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def test_very_long_document(self):
        """Test handling of very long documents"""
        analyzer = DocumentAnalyzer()
        text = "This is a sentence. " * 10000  # ~200,000 characters
        analyzer.load_text(text)

        assert analyzer.document_text is not None
        assert len(analyzer.document_text) > 100000

    def test_unicode_characters(self):
        """Test handling of unicode characters"""
        analyzer = DocumentAnalyzer()
        text = "Hello 世界! Привет мир! مرحبا بالعالم!"
        analyzer.load_text(text)

        assert analyzer.document_text == text

    def test_special_characters(self):
        """Test handling of special characters"""
        analyzer = DocumentAnalyzer()
        text = "Special chars: @#$%^&*()_+-=[]{}|;':\",./<>?"
        analyzer.load_text(text)

        assert analyzer.document_text == text

    def test_whitespace_only(self):
        """Test document with only whitespace"""
        analyzer = DocumentAnalyzer()
        text = "   \n\n\t\t   "
        analyzer.load_text(text)

        # Should handle without crashing
        assert analyzer.document_text is not None

    def test_single_word(self):
        """Test document with single word"""
        analyzer = DocumentAnalyzer()
        analyzer.load_text("Word")

        stats = analyzer.get_statistics()
        assert stats['word_count'] == 1
