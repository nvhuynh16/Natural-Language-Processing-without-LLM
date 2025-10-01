"""
Information Retriever Module
Enables querying and retrieving information from documents
"""

import re
from typing import List, Dict, Union, Optional
from collections import Counter
import math
from .model_config import ModelRegistry


class InformationRetriever:
    """
    Retrieves relevant information from indexed documents
    Supports keyword-based and semantic search with multiple transformer models
    """

    def __init__(self, embedding_model: str = 'minilm'):
        """
        Initialize InformationRetriever

        Args:
            embedding_model: Model key for semantic search (default: 'minilm')
                           Options: 'minilm', 'mpnet', 'bert-base', 'distilbert',
                                   'roberta-base', 'paraphrase-multilingual'
                           Use ModelRegistry.list_embedding_models() to see all options
        """
        self._document = None
        self._sentences = []
        self._indexed = False
        self._embeddings = None
        self._model = None
        self._embedding_model_key = embedding_model
        self._model_info = None

    def index_document(self, document: str) -> None:
        """
        Index a document for retrieval

        Args:
            document: Text content to index
        """
        self._document = document
        # Split into sentences using simple regex
        self._sentences = self._split_into_sentences(document)
        self._indexed = True

        # Initialize semantic search if available
        try:
            from sentence_transformers import SentenceTransformer

            # Get model info from registry
            self._model_info = ModelRegistry.get_embedding_model(self._embedding_model_key)

            # Load the model
            self._model = SentenceTransformer(self._model_info.model_id)
            self._embeddings = self._model.encode(self._sentences)
        except ImportError:
            # Semantic search will not be available
            self._model = None
            self._embeddings = None
        except ValueError as e:
            # Invalid model key
            print(f"Warning: {e}. Semantic search disabled.")
            self._model = None
            self._embeddings = None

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

    def search(
        self,
        query: str,
        method: str = "keyword",
        max_results: int = 5
    ) -> List[Dict[str, Union[str, float, int]]]:
        """
        Search for relevant passages in the indexed document

        Args:
            query: Search query
            method: Search method ('keyword' or 'semantic')
            max_results: Maximum number of results to return

        Returns:
            List of result dictionaries with 'text', 'score', and 'position'

        Raises:
            ValueError: If no document is indexed or method is unsupported
        """
        if not self._indexed:
            raise ValueError("No document indexed. Call index_document() first.")

        if method not in self.get_supported_methods():
            raise ValueError(f"Unsupported search method: {method}")

        if method == "keyword":
            return self._keyword_search(query, max_results)
        elif method == "semantic":
            return self._semantic_search(query, max_results)

    def _keyword_search(self, query: str, max_results: int) -> List[Dict]:
        """
        Perform keyword-based search

        Args:
            query: Search query
            max_results: Maximum number of results

        Returns:
            List of matching results with scores
        """
        query_lower = query.lower()
        query_terms = set(query_lower.split())

        results = []

        for idx, sentence in enumerate(self._sentences):
            sentence_lower = sentence.lower()

            # Calculate relevance score
            score = 0.0

            # Exact phrase match gets highest score
            if query_lower in sentence_lower:
                score += 10.0

            # Count matching terms
            sentence_terms = set(sentence_lower.split())
            matching_terms = query_terms.intersection(sentence_terms)
            term_match_ratio = len(matching_terms) / len(query_terms) if query_terms else 0
            score += term_match_ratio * 5.0

            # Only include if there's some match
            if score > 0:
                results.append({
                    'text': sentence,
                    'score': score,
                    'position': idx
                })

        # Sort by score (descending)
        results.sort(key=lambda x: x['score'], reverse=True)

        return results[:max_results]

    def _semantic_search(self, query: str, max_results: int) -> List[Dict]:
        """
        Perform semantic search using sentence embeddings

        Args:
            query: Search query
            max_results: Maximum number of results

        Returns:
            List of matching results with scores
        """
        if self._model is None or self._embeddings is None:
            raise ValueError("Semantic search not available. Install sentence-transformers.")

        # Encode the query
        query_embedding = self._model.encode([query])[0]

        # Calculate cosine similarity with all sentences
        from numpy import dot
        from numpy.linalg import norm

        results = []
        for idx, (sentence, sent_embedding) in enumerate(zip(self._sentences, self._embeddings)):
            # Cosine similarity
            similarity = dot(query_embedding, sent_embedding) / (
                norm(query_embedding) * norm(sent_embedding)
            )

            results.append({
                'text': sentence,
                'score': float(similarity),
                'position': idx
            })

        # Sort by score (descending)
        results.sort(key=lambda x: x['score'], reverse=True)

        return results[:max_results]

    def answer_question(self, question: str) -> Optional[str]:
        """
        Extract an answer to a specific question

        Args:
            question: Question to answer

        Returns:
            Most relevant answer or None
        """
        if not self._indexed:
            raise ValueError("No document indexed. Call index_document() first.")

        # Use semantic search if available, otherwise keyword
        method = "semantic" if self._model is not None else "keyword"
        results = self.search(question, method=method, max_results=1)

        if results:
            return results[0]['text']
        return None

    def is_indexed(self) -> bool:
        """
        Check if a document is currently indexed

        Returns:
            True if document is indexed
        """
        return self._indexed

    def get_document_length(self) -> int:
        """
        Get the length of the indexed document

        Returns:
            Number of characters in the document
        """
        return len(self._document) if self._document else 0

    @staticmethod
    def get_supported_methods() -> List[str]:
        """
        Get list of supported search methods

        Returns:
            List of method names
        """
        return ['keyword', 'semantic']

    def get_model_info(self) -> Optional[Dict[str, str]]:
        """
        Get information about the current embedding model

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
        List all available embedding models

        Returns:
            List of model keys
        """
        return ModelRegistry.list_embedding_models()

    def __repr__(self) -> str:
        """String representation"""
        model_name = self._model_info.name if self._model_info else "No model"
        if self._indexed:
            return f"InformationRetriever(model={model_name}, indexed={len(self._sentences)} sentences)"
        return f"InformationRetriever(model={self._embedding_model_key})"