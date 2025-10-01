"""
Tests for OCR functionality
Testing OCR backends and document reading with OCR
"""

import pytest
from pathlib import Path
from src.ocr_config import OCRRegistry, OCREngine, list_ocr_backends
from src.document_reader import DocumentReader


class TestOCRRegistry:
    """Test suite for OCRRegistry class"""

    def test_get_backend_tesseract(self):
        """Test getting Tesseract backend"""
        backend = OCRRegistry.get_backend('tesseract')
        assert backend is not None
        assert backend.name == 'Tesseract OCR'
        assert 'tesseract' in backend.backend_id

    def test_get_backend_easyocr(self):
        """Test getting EasyOCR backend"""
        backend = OCRRegistry.get_backend('easyocr')
        assert backend is not None
        assert 'EasyOCR' in backend.name

    def test_get_backend_trocr(self):
        """Test getting TrOCR backend"""
        backend = OCRRegistry.get_backend('trocr')
        assert backend is not None
        assert 'TrOCR' in backend.name

    def test_get_backend_invalid(self):
        """Test getting invalid backend raises error"""
        with pytest.raises(ValueError, match="Unknown OCR backend"):
            OCRRegistry.get_backend('invalid-backend')

    def test_list_backends(self):
        """Test listing all backends"""
        backends = OCRRegistry.list_backends()
        assert isinstance(backends, list)
        assert len(backends) >= 3
        assert 'tesseract' in backends
        assert 'easyocr' in backends
        assert 'trocr' in backends

    def test_backend_has_required_fields(self):
        """Test that backend info has all required fields"""
        backend = OCRRegistry.get_backend('tesseract')
        assert hasattr(backend, 'name')
        assert hasattr(backend, 'backend_id')
        assert hasattr(backend, 'description')
        assert hasattr(backend, 'accuracy')
        assert hasattr(backend, 'speed')
        assert hasattr(backend, 'languages')
        assert hasattr(backend, 'dependencies')

    def test_get_backend_info(self):
        """Test getting detailed backend information"""
        info = OCRRegistry.get_backend_info('tesseract')
        assert 'Backend:' in info
        assert 'Tesseract' in info
        assert 'Dependencies:' in info

    def test_all_backends_have_valid_info(self):
        """Test that all registered backends have valid info"""
        for backend_key in OCRRegistry.list_backends():
            backend = OCRRegistry.get_backend(backend_key)
            assert backend.name
            assert backend.backend_id
            assert backend.description
            assert backend.accuracy in ['high', 'medium', 'low']
            assert backend.speed in ['fast', 'medium', 'slow']
            assert len(backend.dependencies) > 0

    def test_list_ocr_backends_function(self):
        """Test the convenience list_ocr_backends function"""
        # Should not raise any errors
        list_ocr_backends()


class TestDocumentReaderOCR:
    """Test suite for DocumentReader with OCR support"""

    def test_reader_initialization_with_ocr(self):
        """Test that DocumentReader can be initialized with OCR settings"""
        reader = DocumentReader(ocr_backend='tesseract', ocr_language='eng')
        assert reader is not None
        assert reader._ocr_backend == 'tesseract'
        assert reader._ocr_language == 'eng'

    def test_reader_initialization_default_ocr(self):
        """Test default OCR settings"""
        reader = DocumentReader()
        assert reader._ocr_backend == 'tesseract'
        assert reader._ocr_language == 'eng'

    def test_get_supported_formats_includes_images(self):
        """Test that supported formats includes image types"""
        formats = DocumentReader.get_supported_formats()
        assert isinstance(formats, dict)
        assert 'image' in formats
        assert '.png' in formats['image']
        assert '.jpg' in formats['image']
        assert '.jpeg' in formats['image']

    def test_get_supported_formats_includes_pdf(self):
        """Test that supported formats includes PDF"""
        formats = DocumentReader.get_supported_formats()
        assert 'pdf' in formats
        assert '.pdf' in formats['pdf']

    def test_list_ocr_backends(self):
        """Test listing OCR backends from DocumentReader"""
        backends = DocumentReader.list_ocr_backends()
        assert isinstance(backends, list)
        assert 'tesseract' in backends

    def test_get_ocr_info_before_use(self):
        """Test getting OCR info before OCR is used"""
        reader = DocumentReader(ocr_backend='easyocr')
        info = reader.get_ocr_info()
        # Should be None until OCR is actually used
        assert info is None

    def test_repr_with_ocr(self):
        """Test string representation includes OCR backend"""
        reader = DocumentReader(ocr_backend='tesseract')
        repr_str = repr(reader)
        assert 'tesseract' in repr_str.lower()

    @pytest.mark.skip(reason="Requires test image file - integration test")
    def test_read_image_with_tesseract(self, tmp_path):
        """Test reading an image file with Tesseract"""
        # This test requires actual image and Tesseract installed
        # Skip in unit tests, use in integration tests
        pass

    @pytest.mark.skip(reason="Requires test PDF file - integration test")
    def test_read_pdf_text_based(self, tmp_path):
        """Test reading text-based PDF"""
        # This test requires actual PDF and pdfplumber installed
        # Skip in unit tests, use in integration tests
        pass

    @pytest.mark.skip(reason="Requires test PDF file - integration test")
    def test_read_pdf_scanned_with_ocr(self, tmp_path):
        """Test reading scanned PDF with OCR"""
        # This test requires actual scanned PDF and OCR installed
        # Skip in unit tests, use in integration tests
        pass

    def test_ocr_import_error_handling(self):
        """Test graceful handling when OCR backend not available"""
        reader = DocumentReader(ocr_backend='invalid_backend')
        # Should initialize fine, error only when trying to use OCR
        assert reader is not None


class TestOCREngine:
    """Test suite for OCREngine class (unit tests only)"""

    def test_ocr_engine_initialization(self):
        """Test that OCREngine can be created"""
        # This might fail if dependencies not installed, which is expected
        try:
            engine = OCREngine(backend='tesseract', language='eng')
            assert engine is not None
            assert engine.backend_key == 'tesseract'
            assert engine.language == 'eng'
        except ImportError:
            # Expected if pytesseract not installed
            pytest.skip("OCR backend not available")

    def test_ocr_engine_invalid_backend(self):
        """Test that invalid backend raises error"""
        with pytest.raises(ValueError, match="Unknown OCR backend"):
            OCREngine(backend='nonexistent')

    def test_ocr_engine_repr(self):
        """Test string representation of OCR engine"""
        try:
            engine = OCREngine(backend='tesseract')
            repr_str = repr(engine)
            assert 'OCREngine' in repr_str
            assert 'Tesseract' in repr_str
        except ImportError:
            pytest.skip("OCR backend not available")

    @pytest.mark.skip(reason="Requires test image - integration test")
    def test_extract_text_from_image(self):
        """Test extracting text from image"""
        # Integration test - requires actual image
        pass

    @pytest.mark.skip(reason="Requires test image - integration test")
    def test_get_confidence_score(self):
        """Test getting confidence score"""
        # Integration test - requires actual image
        pass


# Integration tests (require actual OCR installation and test files)
@pytest.mark.integration
class TestOCRIntegration:
    """Integration tests for OCR - requires dependencies and test files"""

    @pytest.fixture
    def sample_image_with_text(self, tmp_path):
        """Create a simple test image with text"""
        pytest.skip("Requires PIL/Pillow and actual text rendering")
        # Would create actual image here for integration testing

    def test_full_ocr_workflow(self):
        """Test complete OCR workflow"""
        pytest.skip("Integration test - requires all OCR dependencies")

    def test_multi_backend_comparison(self):
        """Compare results from different OCR backends"""
        pytest.skip("Integration test - requires multiple OCR backends installed")