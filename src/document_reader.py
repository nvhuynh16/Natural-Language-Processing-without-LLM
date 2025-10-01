"""
Document Reader Module
Handles reading text files, images, and PDFs with OCR support
"""

import os
from pathlib import Path
from typing import Union, Dict, List, Optional
from .ocr_config import OCREngine, OCRRegistry


class DocumentReader:
    """
    Reads and processes documents
    Supports text files, images (with OCR), and PDFs
    """

    def __init__(self, ocr_backend: str = 'tesseract', ocr_language: str = 'eng'):
        """
        Initialize DocumentReader with OCR support

        Args:
            ocr_backend: OCR backend to use ('tesseract', 'easyocr', 'trocr', 'paddleocr')
            ocr_language: Language code for OCR (e.g., 'eng', 'spa', 'fra')
        """
        self._last_file_path = None
        self._last_content = None
        self._metadata = {}
        self._ocr_backend = ocr_backend
        self._ocr_language = ocr_language
        self._ocr_engine = None

    def read(self, file_path: Union[str, Path], encoding: str = 'utf-8', use_ocr: bool = None,
             dpi: int = 300, first_page: Optional[int] = None, last_page: Optional[int] = None) -> str:
        """
        Read content from a file (text, image, or PDF)

        Args:
            file_path: Path to the file (string or Path object)
            encoding: Character encoding for text files (default: utf-8)
            use_ocr: Force OCR usage. If None, auto-detect based on file type
            dpi: DPI for OCR processing (default: 300)
            first_page: First page to process for PDFs (1-indexed, default: None = all pages)
            last_page: Last page to process for PDFs (1-indexed, default: None = all pages)

        Returns:
            str: Content of the file

        Raises:
            FileNotFoundError: If the file doesn't exist
        """
        # Convert to Path object for consistent handling
        path = Path(file_path) if isinstance(file_path, str) else file_path

        # Check if file exists
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Store path for metadata
        self._last_file_path = path

        # Determine file type and reading method
        file_extension = path.suffix.lower()

        # Auto-detect if OCR should be used
        if use_ocr is None:
            use_ocr = file_extension in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp', '.gif']

        # Read based on file type
        if use_ocr or file_extension in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp', '.gif']:
            content = self._read_with_ocr(path, dpi=dpi)
        elif file_extension == '.pdf':
            content = self._read_pdf(path, use_ocr=use_ocr, dpi=dpi, first_page=first_page, last_page=last_page)
        else:
            # Read as text file
            with open(path, 'r', encoding=encoding) as f:
                content = f.read()

        # Store for metadata calculation
        self._last_content = content
        self._calculate_metadata()

        return content

    def _read_with_ocr(self, path: Path, dpi: int = 300) -> str:
        """
        Read image file using OCR

        Args:
            path: Path to image file
            dpi: DPI for OCR processing (default: 300)

        Returns:
            Extracted text
        """
        # Initialize OCR engine if not already done
        if self._ocr_engine is None:
            try:
                self._ocr_engine = OCREngine(
                    backend=self._ocr_backend,
                    language=self._ocr_language
                )
            except ImportError as e:
                raise ImportError(
                    f"OCR backend '{self._ocr_backend}' not available. "
                    f"Install required dependencies or use a different backend. "
                    f"See OCRRegistry.list_backends() for options."
                ) from e

        # Extract text
        text = self._ocr_engine.extract_text(path)

        # Get confidence if available
        confidence = self._ocr_engine.get_confidence_score(path)
        if confidence is not None:
            self._metadata['ocr_confidence'] = confidence

        return text

    def _read_pdf(self, path: Path, use_ocr: bool = False, dpi: int = 300,
                  first_page: Optional[int] = None, last_page: Optional[int] = None) -> str:
        """
        Read PDF file (with OCR fallback for scanned PDFs)

        Args:
            path: Path to PDF file
            use_ocr: Force OCR processing (default: False)
            dpi: DPI for OCR processing (default: 300)
            first_page: First page to process (1-indexed, default: None = all pages)
            last_page: Last page to process (1-indexed, default: None = all pages)

        Returns:
            Extracted text
        """
        try:
            import pdfplumber

            text = ""
            with pdfplumber.open(path) as pdf:
                # Determine page range
                total_pages = len(pdf.pages)
                start_idx = (first_page - 1) if first_page else 0
                end_idx = last_page if last_page else total_pages

                # Validate page range
                start_idx = max(0, min(start_idx, total_pages - 1))
                end_idx = max(start_idx + 1, min(end_idx, total_pages))

                # Extract text from specified pages
                for page_num in range(start_idx, end_idx):
                    page = pdf.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

            # If no text extracted or OCR forced, PDF might be scanned - use OCR
            if not text.strip() or use_ocr:
                text = self._read_scanned_pdf_with_ocr(path, dpi=dpi, first_page=first_page, last_page=last_page)

            return text

        except ImportError:
            raise ImportError(
                "PDF support requires pdfplumber. Install: pip install pdfplumber"
            )

    def _read_scanned_pdf_with_ocr(self, path: Path, dpi: int = 300,
                                    first_page: Optional[int] = None, last_page: Optional[int] = None) -> str:
        """
        Read scanned PDF using OCR

        Args:
            path: Path to PDF file
            dpi: DPI for OCR processing (default: 300)
            first_page: First page to process (1-indexed, default: None = all pages)
            last_page: Last page to process (1-indexed, default: None = all pages)

        Returns:
            Extracted text from specified pages
        """
        try:
            from pdf2image import convert_from_path
            import tempfile

            # Convert PDF pages to images
            pages = convert_from_path(path, dpi=dpi, first_page=first_page, last_page=last_page)

            # Initialize OCR if needed
            if self._ocr_engine is None:
                self._ocr_engine = OCREngine(
                    backend=self._ocr_backend,
                    language=self._ocr_language
                )

            # Extract text from each page
            text = ""
            with tempfile.TemporaryDirectory() as tmpdir:
                for i, page in enumerate(pages):
                    # Save page as image
                    img_path = Path(tmpdir) / f"page_{i}.png"
                    page.save(img_path, 'PNG')

                    # Extract text
                    page_text = self._ocr_engine.extract_text(img_path)
                    text += f"\n--- Page {i+1} ---\n{page_text}\n"

            return text

        except ImportError:
            raise ImportError(
                "Scanned PDF support requires pdf2image and poppler. "
                "Install: pip install pdf2image"
            )

    def _calculate_metadata(self) -> None:
        """Calculate and store metadata for the last read file"""
        if self._last_file_path is None:
            return

        # Get file size
        file_size = os.path.getsize(self._last_file_path)

        # Calculate line count
        if self._last_content:
            line_count = len(self._last_content.splitlines())
        else:
            line_count = 0

        # Calculate word count
        if self._last_content:
            word_count = len(self._last_content.split())
        else:
            word_count = 0

        # Store metadata
        self._metadata = {
            'file_path': str(self._last_file_path),
            'file_size': file_size,
            'line_count': line_count,
            'word_count': word_count,
            'file_name': self._last_file_path.name,
            'file_extension': self._last_file_path.suffix
        }

    def get_metadata(self) -> Dict[str, Union[str, int]]:
        """
        Get metadata about the last read file

        Returns:
            dict: Metadata including file_size, line_count, word_count, etc.
        """
        return self._metadata.copy()

    @staticmethod
    def get_supported_formats() -> Dict[str, List[str]]:
        """
        Get list of supported file formats

        Returns:
            dict: Dictionary of format categories and their extensions
        """
        return {
            'text': ['.txt', '.text'],
            'image': ['.png', '.jpg', '.jpeg', '.tiff', '.bmp', '.gif'],
            'pdf': ['.pdf']
        }

    @staticmethod
    def list_ocr_backends() -> List[str]:
        """
        List available OCR backends

        Returns:
            List of OCR backend keys
        """
        return OCRRegistry.list_backends()

    def get_ocr_info(self) -> Optional[Dict[str, str]]:
        """
        Get information about the current OCR configuration

        Returns:
            Dictionary with OCR info or None if OCR not initialized
        """
        if self._ocr_engine is None:
            return None

        return {
            'backend': self._ocr_engine.backend_info.name,
            'backend_id': self._ocr_engine.backend_info.backend_id,
            'language': self._ocr_engine.language,
            'accuracy': self._ocr_engine.backend_info.accuracy,
            'speed': self._ocr_engine.backend_info.speed
        }

    def get_last_content(self) -> str:
        """
        Get the content of the last read file

        Returns:
            str: Content of the last read file, or empty string if no file has been read
        """
        return self._last_content if self._last_content is not None else ""

    def __repr__(self) -> str:
        """String representation of DocumentReader"""
        ocr_info = f", ocr={self._ocr_backend}" if self._ocr_backend else ""
        if self._last_file_path:
            return f"DocumentReader(last_file='{self._last_file_path.name}'{ocr_info})"
        return f"DocumentReader(ocr={self._ocr_backend})"