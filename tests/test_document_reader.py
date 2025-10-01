"""
Tests for document_reader module
Following TDD principles: write tests first, then implement
"""

import pytest
import os
from pathlib import Path
from src.document_reader import DocumentReader


class TestDocumentReader:
    """Test suite for DocumentReader class"""

    @pytest.fixture
    def sample_text_file(self, tmp_path):
        """Create a temporary text file for testing"""
        file_path = tmp_path / "sample.txt"
        content = "This is a sample document.\nIt has multiple lines.\nUsed for testing."
        file_path.write_text(content, encoding='utf-8')
        return file_path

    @pytest.fixture
    def empty_file(self, tmp_path):
        """Create an empty file for testing"""
        file_path = tmp_path / "empty.txt"
        file_path.write_text("", encoding='utf-8')
        return file_path

    @pytest.fixture
    def large_text_file(self, tmp_path):
        """Create a larger text file for testing"""
        file_path = tmp_path / "large.txt"
        content = "Line {}\n" * 1000
        content = content.format(*range(1000))
        file_path.write_text(content, encoding='utf-8')
        return file_path

    def test_reader_initialization(self):
        """Test that DocumentReader can be initialized"""
        reader = DocumentReader()
        assert reader is not None

    def test_read_text_file(self, sample_text_file):
        """Test reading a simple text file"""
        reader = DocumentReader()
        content = reader.read(str(sample_text_file))

        assert content is not None
        assert isinstance(content, str)
        assert "sample document" in content
        assert "multiple lines" in content

    def test_read_nonexistent_file(self):
        """Test that reading a non-existent file raises appropriate error"""
        reader = DocumentReader()

        with pytest.raises(FileNotFoundError):
            reader.read("nonexistent_file.txt")

    def test_read_empty_file(self, empty_file):
        """Test reading an empty file"""
        reader = DocumentReader()
        content = reader.read(str(empty_file))

        assert content == ""

    def test_read_with_different_encodings(self, tmp_path):
        """Test reading files with different encodings"""
        reader = DocumentReader()

        # UTF-8 file
        utf8_file = tmp_path / "utf8.txt"
        utf8_file.write_text("Hello 世界", encoding='utf-8')
        content = reader.read(str(utf8_file))
        assert "世界" in content

    def test_get_file_metadata(self, sample_text_file):
        """Test getting metadata about the file"""
        reader = DocumentReader()
        reader.read(str(sample_text_file))
        metadata = reader.get_metadata()

        assert metadata is not None
        assert 'file_size' in metadata
        assert 'line_count' in metadata
        assert 'word_count' in metadata
        assert metadata['line_count'] == 3

    def test_read_large_file(self, large_text_file):
        """Test reading a larger file"""
        reader = DocumentReader()
        content = reader.read(str(large_text_file))

        assert content is not None
        assert len(content) > 0
        assert "Line 999" in content

    def test_read_preserves_whitespace(self, tmp_path):
        """Test that reading preserves whitespace and formatting"""
        file_path = tmp_path / "whitespace.txt"
        original_content = "Line 1\n\n  Line 3 with spaces\n\tLine 4 with tab"
        file_path.write_text(original_content, encoding='utf-8')

        reader = DocumentReader()
        content = reader.read(str(file_path))

        assert content == original_content

    def test_multiple_reads_same_file(self, sample_text_file):
        """Test reading the same file multiple times"""
        reader = DocumentReader()

        content1 = reader.read(str(sample_text_file))
        content2 = reader.read(str(sample_text_file))

        assert content1 == content2

    def test_read_different_files_sequentially(self, sample_text_file, empty_file):
        """Test reading different files with same reader instance"""
        reader = DocumentReader()

        content1 = reader.read(str(sample_text_file))
        content2 = reader.read(str(empty_file))

        assert len(content1) > 0
        assert len(content2) == 0

        # Metadata should reflect the last read file
        metadata = reader.get_metadata()
        assert metadata['file_size'] == 0

    def test_supported_file_types(self):
        """Test that reader knows which file types it supports"""
        reader = DocumentReader()
        supported = reader.get_supported_formats()

        # Should return dict with format categories
        assert isinstance(supported, dict)
        assert 'text' in supported
        assert 'image' in supported
        assert 'pdf' in supported

        # Check text formats
        assert '.txt' in supported['text']
        assert '.text' in supported['text']

        # Check image formats
        assert '.png' in supported['image']
        assert '.jpg' in supported['image']

        # Check PDF format
        assert '.pdf' in supported['pdf']

    def test_read_with_path_object(self, sample_text_file):
        """Test reading using pathlib.Path object"""
        reader = DocumentReader()
        content = reader.read(sample_text_file)  # Path object, not string

        assert content is not None
        assert "sample document" in content