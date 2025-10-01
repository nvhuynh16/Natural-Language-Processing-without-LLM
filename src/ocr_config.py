"""
OCR Configuration Module
Supports multiple OCR backends for text extraction from images and PDFs
"""

from typing import List, Dict, Optional, Union
from dataclasses import dataclass
from pathlib import Path


@dataclass
class OCRBackendInfo:
    """Information about an OCR backend"""
    name: str
    backend_id: str
    description: str
    accuracy: str  # 'high', 'medium', 'low'
    speed: str     # 'fast', 'medium', 'slow'
    languages: str
    dependencies: List[str]


class OCRRegistry:
    """Registry of available OCR backends"""

    BACKENDS = {
        'tesseract': OCRBackendInfo(
            name='Tesseract OCR',
            backend_id='tesseract',
            description='Industry standard OCR, most widely used (default)',
            accuracy='high',
            speed='medium',
            languages='100+ languages',
            dependencies=['pytesseract', 'Pillow']
        ),
        'easyocr': OCRBackendInfo(
            name='EasyOCR',
            backend_id='easyocr',
            description='Deep learning based, very accurate',
            accuracy='high',
            speed='slow',
            languages='80+ languages',
            dependencies=['easyocr', 'torch']
        ),
        'trocr': OCRBackendInfo(
            name='TrOCR (Hugging Face)',
            backend_id='trocr',
            description='Transformer-based OCR, state-of-the-art',
            accuracy='high',
            speed='slow',
            languages='Primarily English and Latin scripts',
            dependencies=['transformers', 'torch', 'Pillow']
        ),
        'paddleocr': OCRBackendInfo(
            name='PaddleOCR',
            backend_id='paddleocr',
            description='Fast and accurate, multilingual',
            accuracy='high',
            speed='fast',
            languages='80+ languages',
            dependencies=['paddleocr', 'paddlepaddle']
        )
    }

    @classmethod
    def get_backend(cls, backend_key: str = 'tesseract') -> OCRBackendInfo:
        """
        Get OCR backend info by key

        Args:
            backend_key: Key of the backend (default: 'tesseract')

        Returns:
            OCRBackendInfo object

        Raises:
            ValueError: If backend key not found
        """
        if backend_key not in cls.BACKENDS:
            available = ', '.join(cls.BACKENDS.keys())
            raise ValueError(f"Unknown OCR backend: {backend_key}. Available: {available}")
        return cls.BACKENDS[backend_key]

    @classmethod
    def list_backends(cls) -> List[str]:
        """List all available OCR backend keys"""
        return list(cls.BACKENDS.keys())

    @classmethod
    def get_backend_info(cls, backend_key: str) -> str:
        """
        Get detailed information about a backend

        Args:
            backend_key: Backend key

        Returns:
            Formatted string with backend information
        """
        backend = cls.get_backend(backend_key)
        return f"""
Backend: {backend.name}
ID: {backend.backend_id}
Description: {backend.description}
Accuracy: {backend.accuracy}
Speed: {backend.speed}
Languages: {backend.languages}
Dependencies: {', '.join(backend.dependencies)}
"""


def list_ocr_backends() -> None:
    """Print available OCR backends"""
    print("Available OCR Backends:")
    print("-" * 80)
    for key, backend in OCRRegistry.BACKENDS.items():
        print(f"  {key:15} - {backend.description}")
        print(f"  {'':15}   Accuracy: {backend.accuracy}, Speed: {backend.speed}")
        print(f"  {'':15}   Languages: {backend.languages}")
        print()


class OCREngine:
    """Base class for OCR engines"""

    def __init__(self, backend: str = 'tesseract', language: str = 'eng'):
        """
        Initialize OCR engine

        Args:
            backend: OCR backend to use
            language: Language code (e.g., 'eng', 'spa', 'fra')
        """
        self.backend_key = backend
        self.language = language
        self.backend_info = OCRRegistry.get_backend(backend)
        self._engine = None
        self._initialize_backend()

    def _initialize_backend(self):
        """Initialize the selected OCR backend"""
        try:
            if self.backend_key == 'tesseract':
                self._init_tesseract()
            elif self.backend_key == 'easyocr':
                self._init_easyocr()
            elif self.backend_key == 'trocr':
                self._init_trocr()
            elif self.backend_key == 'paddleocr':
                self._init_paddleocr()
        except ImportError as e:
            raise ImportError(
                f"Backend '{self.backend_key}' requires additional dependencies. "
                f"Install: pip install {' '.join(self.backend_info.dependencies)}"
            ) from e

    def _init_tesseract(self):
        """Initialize Tesseract OCR"""
        import pytesseract
        from PIL import Image
        self._engine = pytesseract
        self._image_lib = Image

    def _init_easyocr(self):
        """Initialize EasyOCR"""
        import easyocr
        # Map common language codes to EasyOCR format
        lang_map = {'eng': 'en', 'spa': 'es', 'fra': 'fr', 'deu': 'de', 'chi_sim': 'ch_sim'}
        lang = lang_map.get(self.language, self.language[:2])
        self._engine = easyocr.Reader([lang], gpu=False)

    def _init_trocr(self):
        """Initialize TrOCR (Transformer-based OCR)"""
        from transformers import TrOCRProcessor, VisionEncoderDecoderModel
        from PIL import Image
        self._processor = TrOCRProcessor.from_pretrained('microsoft/trocr-base-printed')
        self._model = VisionEncoderDecoderModel.from_pretrained('microsoft/trocr-base-printed')
        self._image_lib = Image

    def _init_paddleocr(self):
        """Initialize PaddleOCR"""
        from paddleocr import PaddleOCR
        # Map language codes
        lang_map = {'eng': 'en', 'spa': 'es', 'fra': 'fr', 'deu': 'de'}
        lang = lang_map.get(self.language, 'en')
        self._engine = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False)

    def extract_text(self, image_path: Union[str, Path]) -> str:
        """
        Extract text from an image

        Args:
            image_path: Path to image file

        Returns:
            Extracted text
        """
        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        if self.backend_key == 'tesseract':
            return self._extract_tesseract(image_path)
        elif self.backend_key == 'easyocr':
            return self._extract_easyocr(image_path)
        elif self.backend_key == 'trocr':
            return self._extract_trocr(image_path)
        elif self.backend_key == 'paddleocr':
            return self._extract_paddleocr(image_path)

    def _extract_tesseract(self, image_path: Path) -> str:
        """Extract text using Tesseract"""
        image = self._image_lib.open(image_path)
        text = self._engine.image_to_string(image, lang=self.language)
        return text.strip()

    def _extract_easyocr(self, image_path: Path) -> str:
        """Extract text using EasyOCR"""
        results = self._engine.readtext(str(image_path))
        # EasyOCR returns list of (bbox, text, confidence)
        text = ' '.join([result[1] for result in results])
        return text.strip()

    def _extract_trocr(self, image_path: Path) -> str:
        """Extract text using TrOCR"""
        image = self._image_lib.open(image_path).convert("RGB")
        pixel_values = self._processor(image, return_tensors="pt").pixel_values
        generated_ids = self._model.generate(pixel_values)
        text = self._processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        return text.strip()

    def _extract_paddleocr(self, image_path: Path) -> str:
        """Extract text using PaddleOCR"""
        result = self._engine.ocr(str(image_path), cls=True)
        # PaddleOCR returns nested structure
        if result and result[0]:
            text = ' '.join([line[1][0] for line in result[0]])
            return text.strip()
        return ""

    def get_confidence_score(self, image_path: Union[str, Path]) -> Optional[float]:
        """
        Get confidence score for OCR (if supported by backend)

        Args:
            image_path: Path to image file

        Returns:
            Confidence score (0-1) or None if not supported
        """
        if self.backend_key == 'easyocr':
            results = self._engine.readtext(str(image_path))
            if results:
                avg_confidence = sum([r[2] for r in results]) / len(results)
                return avg_confidence
        elif self.backend_key == 'tesseract':
            # Tesseract can provide confidence via image_to_data
            image = self._image_lib.open(image_path)
            data = self._engine.image_to_data(image, output_type=self._engine.Output.DICT)
            confidences = [int(c) for c in data['conf'] if c != '-1']
            if confidences:
                return sum(confidences) / (len(confidences) * 100)  # Normalize to 0-1
        return None

    def __repr__(self) -> str:
        """String representation"""
        return f"OCREngine(backend={self.backend_info.name}, language={self.language})"


if __name__ == "__main__":
    # Demo: list all available OCR backends
    list_ocr_backends()