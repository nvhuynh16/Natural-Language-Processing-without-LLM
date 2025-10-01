"""
Tests for summarizer module
Following TDD principles: write tests first, then implement
"""

import pytest
from src.summarizer import Summarizer


class TestSummarizer:
    """Test suite for Summarizer class"""

    @pytest.fixture
    def sample_document(self):
        """Sample document for testing"""
        return """
        Climate change is one of the most pressing issues of our time.
        Rising global temperatures are causing polar ice caps to melt.
        This leads to rising sea levels that threaten coastal cities.
        Extreme weather events are becoming more frequent and severe.
        Scientists agree that human activities are the primary cause.
        Burning fossil fuels releases greenhouse gases into the atmosphere.
        These gases trap heat and warm the planet.
        We must take action to reduce carbon emissions.
        Renewable energy sources like solar and wind are part of the solution.
        Individual actions and government policies both play important roles.
        """

    @pytest.fixture
    def short_document(self):
        """Short document for testing edge cases"""
        return "This is a very short document with only two sentences. It tests edge cases."

    @pytest.fixture
    def long_document(self):
        """Longer document for testing"""
        return """
        The Internet has revolutionized communication and information sharing.
        It began as a military project called ARPANET in the 1960s.
        Tim Berners-Lee invented the World Wide Web in 1989.
        The web made the Internet accessible to the general public.
        Search engines like Google changed how we find information.
        Social media platforms transformed how people connect and communicate.
        E-commerce enabled businesses to reach global markets.
        Cloud computing allows storage and processing of data remotely.
        Mobile devices made the Internet accessible anywhere, anytime.
        The Internet of Things connects everyday devices to the network.
        Cybersecurity has become increasingly important as threats evolve.
        Privacy concerns arise from data collection by companies and governments.
        Net neutrality debates focus on equal access to all content.
        The digital divide highlights inequality in Internet access.
        Artificial intelligence and machine learning are shaping the Internet's future.
        """

    def test_summarizer_initialization(self):
        """Test that Summarizer can be initialized"""
        summarizer = Summarizer()
        assert summarizer is not None

    def test_extractive_summarization(self, sample_document):
        """Test extractive summarization (selecting key sentences)"""
        summarizer = Summarizer()
        summary = summarizer.summarize(sample_document, method="extractive", max_sentences=3)

        assert summary is not None
        assert isinstance(summary, str)
        assert len(summary) < len(sample_document)
        # Summary should contain complete sentences from original
        summary_sentences = [s.strip() for s in summary.split('.') if s.strip()]
        assert len(summary_sentences) <= 3

    def test_abstractive_summarization(self, sample_document):
        """Test abstractive summarization (generating new text)"""
        summarizer = Summarizer()
        summary = summarizer.summarize(sample_document, method="abstractive")

        assert summary is not None
        assert isinstance(summary, str)
        assert len(summary) < len(sample_document)

    def test_summarize_with_max_length(self, long_document):
        """Test summarization with max_length parameter"""
        summarizer = Summarizer()
        summary = summarizer.summarize(
            long_document,
            method="extractive",
            max_sentences=2
        )

        sentences = [s.strip() for s in summary.split('.') if s.strip()]
        assert len(sentences) <= 2

    def test_summarize_short_document(self, short_document):
        """Test summarizing a document that's already short"""
        summarizer = Summarizer()
        summary = summarizer.summarize(short_document, method="extractive", max_sentences=3)

        # Summary should not be longer than original
        assert len(summary) <= len(short_document)

    def test_summarize_empty_document(self):
        """Test summarizing an empty document"""
        summarizer = Summarizer()

        with pytest.raises(ValueError, match="Cannot summarize empty"):
            summarizer.summarize("", method="extractive")

    def test_summarize_preserves_key_information(self, sample_document):
        """Test that summary preserves key information"""
        summarizer = Summarizer()
        summary = summarizer.summarize(sample_document, method="extractive", max_sentences=2)

        # Should contain at least one key concept from the original
        key_terms = ["climate change", "greenhouse gases", "carbon emissions", "renewable energy"]
        assert any(term in summary.lower() for term in key_terms)

    def test_get_supported_methods(self):
        """Test getting list of supported summarization methods"""
        summarizer = Summarizer()
        methods = summarizer.get_supported_methods()

        assert 'extractive' in methods
        assert 'abstractive' in methods

    def test_invalid_summarization_method(self, sample_document):
        """Test using an unsupported summarization method"""
        summarizer = Summarizer()

        with pytest.raises(ValueError, match="Unsupported summarization method"):
            summarizer.summarize(sample_document, method="invalid_method")

    def test_extractive_summary_uses_sentence_scoring(self, long_document):
        """Test that extractive summarization scores sentences properly"""
        summarizer = Summarizer()
        summary = summarizer.summarize(long_document, method="extractive", max_sentences=3)

        # Summary should not just be the first N sentences
        first_three_sentences = '. '.join(long_document.split('.')[:3])
        assert summary.strip() != first_three_sentences.strip()

    def test_summary_is_coherent(self, sample_document):
        """Test that summary maintains coherence"""
        summarizer = Summarizer()
        summary = summarizer.summarize(sample_document, method="extractive", max_sentences=2)

        # Summary should be valid text (not empty, has words)
        assert len(summary.split()) > 5

    def test_multiple_summarizations_same_document(self, sample_document):
        """Test multiple summarizations of the same document"""
        summarizer = Summarizer()

        summary1 = summarizer.summarize(sample_document, method="extractive", max_sentences=2)
        summary2 = summarizer.summarize(sample_document, method="extractive", max_sentences=2)

        # Should produce consistent results
        assert summary1 == summary2

    def test_different_summary_lengths(self, long_document):
        """Test generating summaries of different lengths"""
        summarizer = Summarizer()

        short_summary = summarizer.summarize(long_document, method="extractive", max_sentences=2)
        long_summary = summarizer.summarize(long_document, method="extractive", max_sentences=5)

        assert len(short_summary) < len(long_summary)

    def test_summarize_with_ratio(self, long_document):
        """Test summarization with compression ratio"""
        summarizer = Summarizer()
        summary = summarizer.summarize(
            long_document,
            method="extractive",
            ratio=0.3  # 30% of original length
        )

        assert len(summary) < len(long_document)
        # Should be roughly 30% of original (with some tolerance)
        ratio = len(summary) / len(long_document)
        assert 0.15 < ratio < 0.45

    def test_get_summary_statistics(self, sample_document):
        """Test getting statistics about the summary"""
        summarizer = Summarizer()
        summary = summarizer.summarize(sample_document, method="extractive", max_sentences=2)
        stats = summarizer.get_statistics()

        assert stats is not None
        assert 'original_length' in stats
        assert 'summary_length' in stats
        assert 'compression_ratio' in stats
        assert stats['original_length'] > stats['summary_length']