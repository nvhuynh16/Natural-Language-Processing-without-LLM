"""
Document Analyzer
=================

A professional NLP toolkit for document processing, information retrieval,
and text analysis without requiring Large Language Models (LLMs).

This module provides a unified interface for:
- Loading documents from various sources (text, PDF, images)
- Extractive and abstractive summarization
- Keyword-based and semantic search
- Information retrieval and question answering

Author: NLP Document Processing Project
License: MIT
"""

import os
from typing import Optional, List, Dict, Union, Tuple
import numpy as np

from .document_reader import DocumentReader
from .information_retriever import InformationRetriever
from .summarizer import Summarizer
from .table_extractor import TableExtractor


class DocumentAnalyzer:
    """
    Main interface for document analysis and information retrieval.

    This class provides a high-level API for processing documents and
    extracting information using classical NLP techniques including
    TF-IDF, extractive summarization, and keyword search.

    Parameters
    ----------
    use_semantic_search : bool, optional (default=False)
        Whether to enable semantic search using sentence embeddings.
        Requires sentence-transformers library. If False, only keyword-based
        search will be available.
    cache_embeddings : bool, optional (default=True)
        Whether to cache document embeddings for faster repeated queries.
        Only applicable when use_semantic_search=True.

    Attributes
    ----------
    document_text : str or None
        Currently loaded document text
    document_metadata : dict
        Metadata about the loaded document (source, length, etc.)

    Examples
    --------
    >>> from src.document_analyzer import DocumentAnalyzer
    >>>
    >>> # Initialize analyzer
    >>> analyzer = DocumentAnalyzer()
    >>>
    >>> # Load document from text
    >>> text = "Your document text here..."
    >>> analyzer.load_text(text)
    >>>
    >>> # Load document from PDF with OCR
    >>> analyzer.load_from_pdf("document.pdf", use_ocr=True)
    >>>
    >>> # Query the document
    >>> results = analyzer.search("radar calibration", max_results=3)
    >>>
    >>> # Generate summary
    >>> summary = analyzer.summarize(method="extractive", max_sentences=5)
    >>> print(summary)

    Notes
    -----
    This library uses classical NLP techniques rather than Large Language Models
    (LLMs) to provide fast, resource-efficient document analysis. While LLMs
    may provide better results for complex reasoning tasks, this library excels
    at rapid information retrieval and summarization without requiring GPU
    resources or API calls.

    References
    ----------
    .. [1] Mihalcea, R., & Tarau, P. (2004). "TextRank: Bringing order into text."
           Proceedings of EMNLP, 404-411.
    .. [2] Řehůřek, R., & Sojka, P. (2010). "Software framework for topic modelling
           with large corpora." Proceedings of LREC Workshop on New Challenges for
           NLP Frameworks.
    """

    def __init__(
        self,
        use_semantic_search: bool = False,
        cache_embeddings: bool = True
    ):
        self.reader = DocumentReader()
        self.retriever = InformationRetriever()
        self.summarizer = Summarizer()
        self.table_extractor = TableExtractor()

        self.use_semantic_search = use_semantic_search
        self.cache_embeddings = cache_embeddings

        self.document_text: Optional[str] = None
        self.document_metadata: Dict = {}
        self._is_indexed = False

    def load_text(self, text: str, metadata: Optional[Dict] = None) -> None:
        """
        Load document from a text string.

        Parameters
        ----------
        text : str
            The document text to analyze
        metadata : dict, optional
            Additional metadata about the document (title, author, etc.)

        Returns
        -------
        None

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> text = "The quick brown fox jumps over the lazy dog."
        >>> analyzer.load_text(text)
        """
        self.document_text = text
        self.document_metadata = {
            'source': 'text_string',
            'length_chars': len(text),
            'length_words': len(text.split()),
            **(metadata or {})
        }
        self._index_document()

    def load_from_file(
        self,
        file_path: str,
        use_ocr: bool = False
    ) -> Tuple[str, str]:
        """
        Load document from a file (auto-detects format).

        Supports .txt, .pdf, and common image formats (.png, .jpg, .jpeg, .tiff).

        Parameters
        ----------
        file_path : str
            Path to the document file
        use_ocr : bool, optional (default=False)
            Whether to use OCR for PDF files. If False, attempts to extract
            text directly from PDF. If True or if direct extraction fails,
            uses OCR (requires Tesseract).

        Returns
        -------
        status : str
            Status message ('success', 'ocr_success', 'direct_success')
        text : str
            Extracted text content

        Raises
        ------
        FileNotFoundError
            If the specified file does not exist
        ValueError
            If the file format is not supported

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> status, text = analyzer.load_from_file("document.pdf", use_ocr=True)
        >>> print(f"Loaded {len(text)} characters")

        Notes
        -----
        OCR quality depends on image quality and document complexity. For
        complex layouts or low-quality scans, consider using specialized
        OCR services or LLM-based document understanding models.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()

        if ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            status, text = self.load_from_image(file_path)
        elif ext == '.pdf':
            status, text = self.load_from_pdf(file_path, use_ocr=use_ocr)
        elif ext == '.txt':
            text = self.reader.read(file_path)
            status = 'success'
        else:
            raise ValueError(f"Unsupported file format: {ext}")

        self.document_text = text
        self.document_metadata = {
            'source': file_path,
            'format': ext,
            'length_chars': len(text),
            'length_words': len(text.split()),
        }
        self._index_document()

        return status, text

    def load_from_pdf(
        self,
        pdf_path: str,
        use_ocr: bool = False,
        dpi: int = 300,
        first_page: Optional[int] = None,
        last_page: Optional[int] = None
    ) -> Tuple[str, str]:
        """
        Load document from PDF file.

        Parameters
        ----------
        pdf_path : str
            Path to the PDF file
        use_ocr : bool, optional (default=False)
            Whether to force OCR processing. If False, attempts direct text
            extraction first.
        dpi : int, optional (default=300)
            DPI for image conversion when using OCR. Higher values improve
            quality but increase processing time. Standard: 300 DPI.
        first_page : int, optional
            First page to process (1-indexed). If None, starts from first page.
        last_page : int, optional
            Last page to process (1-indexed). If None, processes to last page.

        Returns
        -------
        status : str
            Extraction method used ('direct_success', 'ocr_success', 'failed')
        text : str
            Extracted text content

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> # Load entire PDF with OCR
        >>> status, text = analyzer.load_from_pdf("report.pdf", use_ocr=True)
        >>>
        >>> # Load specific pages with high-quality OCR
        >>> status, text = analyzer.load_from_pdf(
        ...     "report.pdf",
        ...     use_ocr=True,
        ...     dpi=300,
        ...     first_page=10,
        ...     last_page=15
        ... )

        Notes
        -----
        OCR Warning: The built-in OCR (Tesseract) is designed for simple,
        clean documents. For complex layouts, handwritten text, or low-quality
        scans, consider using:
        - Specialized OCR services (Azure Computer Vision, Google Cloud Vision)
        - LLM-based document understanding (GPT-4 Vision, Claude Vision)
        - Commercial OCR software (ABBYY FineReader)

        References
        ----------
        .. [1] Smith, R. (2007). "An Overview of the Tesseract OCR Engine."
               Ninth International Conference on Document Analysis and
               Recognition (ICDAR 2007), vol. 2, pp. 629-633.
        """
        text = self.reader.read(pdf_path, use_ocr=use_ocr, dpi=dpi, first_page=first_page, last_page=last_page)
        status = 'ocr_success' if use_ocr else 'direct_success'

        self.document_text = text
        self.document_metadata = {
            'source': pdf_path,
            'format': '.pdf',
            'extraction_method': status,
            'length_chars': len(text),
            'length_words': len(text.split()),
            'ocr_dpi': dpi if 'ocr' in status else None,
            'page_range': (first_page, last_page) if first_page or last_page else None
        }
        self._index_document()

        return status, text

    def load_from_image(
        self,
        image_path: str,
        dpi: Optional[int] = None
    ) -> Tuple[str, str]:
        """
        Load document from image file using OCR.

        Parameters
        ----------
        image_path : str
            Path to the image file (.png, .jpg, .jpeg, .tiff, etc.)
        dpi : int, optional
            DPI setting for OCR. If None, uses image's native resolution.

        Returns
        -------
        status : str
            'ocr_success' if successful, 'failed' otherwise
        text : str
            Extracted text content

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> status, text = analyzer.load_from_image("scanned_page.png")
        >>> print(f"Extracted {len(text.split())} words")
        """
        dpi_value = dpi if dpi is not None else 300
        text = self.reader.read(image_path, use_ocr=True, dpi=dpi_value)
        status = 'ocr_success'

        self.document_text = text
        self.document_metadata = {
            'source': image_path,
            'format': os.path.splitext(image_path)[1],
            'extraction_method': status,
            'length_chars': len(text),
            'length_words': len(text.split()),
        }
        self._index_document()

        return status, text

    def search(
        self,
        query: str,
        method: str = 'keyword',
        max_results: int = 5
    ) -> List[Dict[str, Union[str, float]]]:
        """
        Search for relevant passages in the document.

        Parameters
        ----------
        query : str
            Search query or question
        method : {'keyword', 'semantic'}, optional (default='keyword')
            Search method to use:
            - 'keyword': TF-IDF based keyword matching (fast, no dependencies)
            - 'semantic': Embedding-based semantic search (requires sentence-transformers)
        max_results : int, optional (default=5)
            Maximum number of results to return

        Returns
        -------
        results : list of dict
            List of search results, each containing:
            - 'text': str, the relevant text passage
            - 'score': float, relevance score (higher is better)
            - 'start_pos': int, character position in document (for keyword search)

        Raises
        ------
        ValueError
            If document is not loaded or if semantic search is requested but not available

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> analyzer.load_from_file("document.pdf")
        >>>
        >>> # Keyword search
        >>> results = analyzer.search("machine learning", method="keyword", max_results=3)
        >>> for r in results:
        ...     print(f"Score: {r['score']:.3f}")
        ...     print(f"Text: {r['text'][:100]}...")
        >>>
        >>> # Semantic search (if available)
        >>> results = analyzer.search(
        ...     "What is the main conclusion?",
        ...     method="semantic",
        ...     max_results=3
        ... )

        Notes
        -----
        Keyword search uses TF-IDF (Term Frequency-Inverse Document Frequency)
        to rank passages by relevance. Semantic search uses sentence embeddings
        to find passages with similar meaning, even if they use different words.

        For simple factual queries, keyword search is often sufficient and much
        faster. For complex questions or conceptual queries, semantic search
        may provide better results.

        References
        ----------
        .. [1] Salton, G., & Buckley, C. (1988). "Term-weighting approaches in
               automatic text retrieval." Information Processing & Management,
               24(5), 513-523.
        .. [2] Reimers, N., & Gurevych, I. (2019). "Sentence-BERT: Sentence
               Embeddings using Siamese BERT-Networks." Proceedings of EMNLP.
        """
        if not self._is_indexed:
            raise ValueError("No document loaded. Call load_text(), load_from_file(), or load_from_pdf() first.")

        if method == 'semantic' and not self.use_semantic_search:
            raise ValueError(
                "Semantic search not available. Initialize DocumentAnalyzer with "
                "use_semantic_search=True and install sentence-transformers."
            )

        return self.retriever.search(query, method=method, max_results=max_results)

    def summarize(
        self,
        method: str = 'extractive',
        max_sentences: Optional[int] = 5,
        ratio: Optional[float] = None
    ) -> str:
        """
        Generate a summary of the document.

        Parameters
        ----------
        method : {'extractive', 'abstractive'}, optional (default='extractive')
            Summarization method:
            - 'extractive': Select key sentences from document (fast, accurate)
            - 'abstractive': Generate new summary text (requires transformer model)
        max_sentences : int, optional (default=5)
            Maximum number of sentences in summary (for extractive method)
        ratio : float, optional
            Compression ratio (0.0 to 1.0) for summary length
            (for extractive method, alternative to max_sentences)

        Returns
        -------
        summary : str
            Generated summary text

        Raises
        ------
        ValueError
            If document is not loaded

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> analyzer.load_from_file("research_paper.pdf")
        >>>
        >>> # Extractive summary (fast, no model required)
        >>> summary = analyzer.summarize(method="extractive", max_sentences=5)
        >>> print(summary)
        >>>
        >>> # Abstractive summary (requires model)
        >>> summary = analyzer.summarize(method="abstractive")
        >>> print(summary)
        >>>
        >>> # Extractive with compression ratio
        >>> summary = analyzer.summarize(method="extractive", ratio=0.3)  # 30% of original
        >>> print(summary)

        Notes
        -----
        Extractive summarization selects the most important sentences from the
        document using TextRank algorithm [1]. It preserves original wording
        and is fast, but may lack coherence between sentences.

        Abstractive summarization generates new text using sequence-to-sequence
        models (BART, T5). It can produce more coherent summaries but requires
        more computational resources and may introduce factual errors.

        For most use cases, extractive summarization provides the best balance
        of speed, accuracy, and resource efficiency.

        References
        ----------
        .. [1] Mihalcea, R., & Tarau, P. (2004). "TextRank: Bringing order into text."
               Proceedings of EMNLP, 404-411.
        .. [2] Lewis, M., et al. (2020). "BART: Denoising Sequence-to-Sequence
               Pre-training for Natural Language Generation, Translation, and
               Comprehension." Proceedings of ACL.
        """
        if self.document_text is None:
            raise ValueError("No document loaded. Call load_text(), load_from_file(), or load_from_pdf() first.")

        return self.summarizer.summarize(
            self.document_text,
            method=method,
            max_sentences=max_sentences,
            ratio=ratio
        )

    def extract_tables(self) -> List[List[List[str]]]:
        """
        Extract tables from the document.

        Returns
        -------
        tables : list of list of list
            List of tables, where each table is a list of rows,
            and each row is a list of cell values

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> analyzer.load_from_pdf("report.pdf")
        >>> tables = analyzer.extract_tables()
        >>> print(f"Found {len(tables)} tables")
        """
        if self.document_text is None:
            raise ValueError("No document loaded.")

        return self.table_extractor.extract_tables(self.document_text)

    def export_tables_to_csv(
        self,
        output_dir: str = 'data/output',
        prefix: str = 'table'
    ) -> List[str]:
        """
        Export extracted tables to CSV files.

        Parameters
        ----------
        output_dir : str, optional (default='data/output')
            Directory to save CSV files
        prefix : str, optional (default='table')
            Prefix for CSV filenames

        Returns
        -------
        file_paths : list of str
            Paths to created CSV files

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> analyzer.load_from_pdf("report.pdf")
        >>> csv_files = analyzer.export_tables_to_csv(output_dir="output")
        >>> print(f"Exported {len(csv_files)} tables")
        """
        tables = self.extract_tables()
        return self.table_extractor.export_all_tables(
            tables,
            output_dir=output_dir,
            prefix=prefix
        )

    def get_statistics(self) -> Dict[str, Union[int, float, str]]:
        """
        Get statistics about the loaded document.

        Returns
        -------
        stats : dict
            Dictionary containing:
            - 'char_count': int, number of characters
            - 'word_count': int, number of words
            - 'sentence_count': int, estimated number of sentences
            - 'avg_word_length': float, average word length
            - 'source': str, document source
            - Additional metadata fields

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> analyzer.load_from_file("document.pdf")
        >>> stats = analyzer.get_statistics()
        >>> print(f"Document has {stats['word_count']} words")
        """
        if self.document_text is None:
            raise ValueError("No document loaded.")

        words = self.document_text.split()
        sentences = self.document_text.count('.') + self.document_text.count('!') + self.document_text.count('?')

        stats = {
            'char_count': len(self.document_text),
            'word_count': len(words),
            'sentence_count': sentences,
            'avg_word_length': np.mean([len(w) for w in words]) if words else 0,
            **self.document_metadata
        }

        return stats

    def _index_document(self) -> None:
        """Index the document for search (internal method)."""
        if self.document_text:
            self.retriever.index_document(self.document_text)
            self._is_indexed = True

    def reset(self) -> None:
        """
        Clear loaded document and reset analyzer state.

        Examples
        --------
        >>> analyzer = DocumentAnalyzer()
        >>> analyzer.load_text("Some text...")
        >>> analyzer.reset()  # Clear everything
        """
        self.document_text = None
        self.document_metadata = {}
        self._is_indexed = False
        self.retriever = InformationRetriever()
