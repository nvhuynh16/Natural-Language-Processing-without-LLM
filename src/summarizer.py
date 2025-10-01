"""
Summarizer Module
Generates summaries of documents using extractive and abstractive methods
"""

import re
from typing import List, Dict, Optional, Union
from collections import Counter
import math
from .model_config import ModelRegistry


class Summarizer:
    """
    Generates summaries from documents
    Supports both extractive and abstractive summarization with multiple transformer models
    """

    def __init__(self, summarization_model: str = 'bart-large'):
        """
        Initialize Summarizer

        Args:
            summarization_model: Model key for abstractive summarization (default: 'bart-large')
                                Options: 'bart-large', 'bart-base', 't5-small', 't5-base',
                                        't5-large', 'pegasus-cnn', 'pegasus-xsum',
                                        'distilbart', 'led-base'
                                Use ModelRegistry.list_summarization_models() to see all options
        """
        self._statistics = {}
        self._transformers_available = False
        self._summarization_pipeline = None
        self._summarization_model_key = summarization_model
        self._model_info = None

        # Try to import transformers for abstractive summarization
        try:
            from transformers import pipeline

            # Get model info from registry
            self._model_info = ModelRegistry.get_summarization_model(summarization_model)

            # Load the model
            # Special handling for T5 models which need task prefix
            if 't5' in self._model_info.model_id.lower():
                self._summarization_pipeline = pipeline(
                    "summarization",
                    model=self._model_info.model_id,
                    tokenizer=self._model_info.model_id
                )
            else:
                self._summarization_pipeline = pipeline(
                    "summarization",
                    model=self._model_info.model_id
                )
            self._transformers_available = True
        except (ImportError, Exception) as e:
            print(f"Warning: Could not load summarization model. Using extractive fallback. Error: {e}")
            self._summarization_pipeline = None

    def summarize(
        self,
        text: str,
        method: str = "extractive",
        max_sentences: Optional[int] = None,
        ratio: Optional[float] = None
    ) -> str:
        """
        Generate a summary of the input text

        Args:
            text: Input text to summarize
            method: Summarization method ('extractive' or 'abstractive')
            max_sentences: Maximum number of sentences in summary (for extractive)
            ratio: Compression ratio (0-1, for extractive)

        Returns:
            Summary text

        Raises:
            ValueError: If text is empty or method is unsupported
        """
        if not text or not text.strip():
            raise ValueError("Cannot summarize empty text")

        if method not in self.get_supported_methods():
            raise ValueError(f"Unsupported summarization method: {method}")

        # Store original length for statistics
        original_length = len(text)

        if method == "extractive":
            summary = self._extractive_summarize(text, max_sentences, ratio)
        elif method == "abstractive":
            summary = self._abstractive_summarize(text)
        else:
            raise ValueError(f"Unsupported summarization method: {method}")

        # Calculate statistics
        self._statistics = {
            'original_length': original_length,
            'summary_length': len(summary),
            'compression_ratio': len(summary) / original_length if original_length > 0 else 0,
            'method': method
        }

        return summary

    def _extractive_summarize(
        self,
        text: str,
        max_sentences: Optional[int] = None,
        ratio: Optional[float] = None
    ) -> str:
        """
        Perform extractive summarization by selecting key sentences

        Args:
            text: Input text
            max_sentences: Maximum number of sentences
            ratio: Compression ratio

        Returns:
            Extractive summary
        """
        # Split into sentences
        sentences = self._split_into_sentences(text)

        if not sentences:
            return ""

        # If document is very short, return as-is
        if len(sentences) <= 2:
            return text.strip()

        # Determine target number of sentences
        if max_sentences is not None:
            target_sentences = min(max_sentences, len(sentences))
        elif ratio is not None:
            target_sentences = max(1, int(len(sentences) * ratio))
        else:
            # Default to ~30% of sentences
            target_sentences = max(1, len(sentences) // 3)

        # Score sentences
        sentence_scores = self._score_sentences(sentences)

        # Get top sentences
        scored_sentences = [
            (idx, score, sent)
            for idx, (sent, score) in enumerate(zip(sentences, sentence_scores))
        ]
        scored_sentences.sort(key=lambda x: x[1], reverse=True)

        # Select top sentences
        selected = scored_sentences[:target_sentences]

        # Sort by original position to maintain coherence
        selected.sort(key=lambda x: x[0])

        # Reconstruct summary
        summary = '. '.join(s[2] for s in selected)
        if not summary.endswith('.'):
            summary += '.'

        return summary

    def _abstractive_summarize(self, text: str) -> str:
        """
        Perform abstractive summarization using transformers

        Args:
            text: Input text

        Returns:
            Abstractive summary
        """
        if not self._transformers_available or self._summarization_pipeline is None:
            # Fall back to extractive if transformers not available
            return self._extractive_summarize(text, max_sentences=3)

        # Truncate text if too long (different models have different limits)
        max_length = 1024
        if 'led' in self._model_info.model_id.lower():
            max_length = 16384  # LED can handle much longer
        elif 't5' in self._model_info.model_id.lower():
            max_length = 512  # T5 is more conservative

        if len(text) > max_length:
            text = text[:max_length]

        try:
            # T5 models need task prefix
            if 't5' in self._model_info.model_id.lower():
                text = "summarize: " + text

            # Generate summary with model-specific parameters
            if 't5' in self._model_info.model_id.lower():
                # T5 parameters
                result = self._summarization_pipeline(
                    text,
                    max_length=150,
                    min_length=30,
                    do_sample=False,
                    early_stopping=True
                )
            else:
                # BART/Pegasus parameters
                result = self._summarization_pipeline(
                    text,
                    max_length=130,
                    min_length=30,
                    do_sample=False
                )

            summary = result[0]['summary_text']

            # Clean up T5 prefix if present
            if summary.startswith('summarize: '):
                summary = summary[11:]

            return summary
        except Exception as e:
            print(f"Warning: Abstractive summarization failed: {e}. Falling back to extractive.")
            # Fall back to extractive on any error
            return self._extractive_summarize(text, max_sentences=3)

    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences

        Args:
            text: Input text

        Returns:
            List of sentences
        """
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        # Clean up whitespace and filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences

    def _score_sentences(self, sentences: List[str]) -> List[float]:
        """
        Score sentences based on word frequency (TF-IDF-like)

        Args:
            sentences: List of sentences

        Returns:
            List of scores corresponding to each sentence
        """
        # Tokenize and count word frequencies
        all_words = []
        for sentence in sentences:
            words = [w.lower() for w in re.findall(r'\b\w+\b', sentence)]
            all_words.extend(words)

        # Calculate word frequencies
        word_freq = Counter(all_words)

        # Remove very common words (simple stopword removal)
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                        'of', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has',
                        'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may',
                        'might', 'must', 'can', 'this', 'that', 'these', 'those', 'it', 'its'}

        # Score each sentence
        scores = []
        for sentence in sentences:
            words = [w.lower() for w in re.findall(r'\b\w+\b', sentence)]
            # Filter out stopwords
            words = [w for w in words if w not in common_words]

            if not words:
                scores.append(0.0)
                continue

            # Sum of word frequencies, normalized by sentence length
            score = sum(word_freq[w] for w in words) / len(words)
            scores.append(score)

        return scores

    def get_statistics(self) -> Dict[str, Union[int, float, str]]:
        """
        Get statistics about the last summarization

        Returns:
            Dictionary with statistics
        """
        return self._statistics.copy()

    @staticmethod
    def get_supported_methods() -> List[str]:
        """
        Get list of supported summarization methods

        Returns:
            List of method names
        """
        return ['extractive', 'abstractive']

    def get_model_info(self) -> Optional[Dict[str, Union[str, int]]]:
        """
        Get information about the current summarization model

        Returns:
            Dictionary with model information or None if not loaded
        """
        if self._model_info is None:
            return None

        return {
            'name': self._model_info.name,
            'model_id': self._model_info.model_id,
            'description': self._model_info.description,
            'size_mb': self._model_info.size_mb
        }

    @staticmethod
    def list_available_models() -> List[str]:
        """
        List all available summarization models

        Returns:
            List of model keys
        """
        return ModelRegistry.list_summarization_models()

    def __repr__(self) -> str:
        """String representation"""
        model_name = self._model_info.name if self._model_info else self._summarization_model_key
        return f"Summarizer(model={model_name}, methods={', '.join(self.get_supported_methods())})"