"""
Tests for table_extractor module
Following TDD principles: write tests first, then implement
"""

import pytest
import os
from pathlib import Path
from src.table_extractor import TableExtractor


class TestTableExtractor:
    """Test suite for TableExtractor class"""

    @pytest.fixture
    def simple_table_text(self):
        """Simple table in text format"""
        return """
        Product     Price    Quantity
        Laptop      999      5
        Mouse       25       50
        Keyboard    75       30
        """

    @pytest.fixture
    def pipe_delimited_table(self):
        """Pipe-delimited table"""
        return """
        | Name    | Age | City        |
        | Alice   | 30  | New York    |
        | Bob     | 25  | Los Angeles |
        | Charlie | 35  | Chicago     |
        """

    @pytest.fixture
    def tab_delimited_table(self):
        """Tab-delimited table"""
        return "Name\tAge\tSalary\nJohn\t28\t50000\nJane\t32\t65000\nJack\t45\t80000"

    @pytest.fixture
    def document_with_multiple_tables(self):
        """Document containing multiple tables"""
        return """
        Here is some introductory text about sales data.

        Q1 Sales:
        Product    Revenue
        Widget     10000
        Gadget     15000

        And here is some more text describing the data.

        Q2 Sales:
        Product    Revenue
        Widget     12000
        Gadget     18000

        That concludes the sales report.
        """

    @pytest.fixture
    def document_without_table(self):
        """Document with no tables"""
        return """
        This is a regular document with no tables.
        It has multiple paragraphs and sentences.
        But no structured data in table format.
        """

    def test_extractor_initialization(self):
        """Test that TableExtractor can be initialized"""
        extractor = TableExtractor()
        assert extractor is not None

    def test_detect_table(self, simple_table_text):
        """Test detecting a table in text"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(simple_table_text)

        assert len(tables) > 0
        assert tables[0] is not None

    def test_extract_simple_table(self, simple_table_text):
        """Test extracting a simple aligned table"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(simple_table_text)

        assert len(tables) == 1
        table = tables[0]

        # Check structure
        assert len(table['headers']) == 3
        assert 'Product' in table['headers']
        assert 'Price' in table['headers']
        assert 'Quantity' in table['headers']

        # Check rows
        assert len(table['rows']) == 3

    def test_extract_pipe_delimited_table(self, pipe_delimited_table):
        """Test extracting pipe-delimited table"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(pipe_delimited_table)

        assert len(tables) == 1
        table = tables[0]

        assert len(table['headers']) == 3
        assert 'Name' in table['headers']
        assert len(table['rows']) == 3

    def test_extract_tab_delimited_table(self, tab_delimited_table):
        """Test extracting tab-delimited table"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(tab_delimited_table)

        assert len(tables) == 1
        table = tables[0]

        assert 'Name' in table['headers']
        assert 'Age' in table['headers']
        assert len(table['rows']) == 3

    def test_export_to_csv(self, simple_table_text, tmp_path):
        """Test exporting table to CSV file"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(simple_table_text)

        output_file = tmp_path / "output.csv"
        extractor.export_to_csv(tables[0], str(output_file))

        # Verify file was created
        assert output_file.exists()

        # Verify content
        content = output_file.read_text()
        assert 'Product' in content
        assert 'Laptop' in content

    def test_export_multiple_tables(self, document_with_multiple_tables, tmp_path):
        """Test exporting multiple tables to separate CSV files"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(document_with_multiple_tables)

        assert len(tables) >= 2

        # Export all tables
        output_files = extractor.export_all_tables(tables, str(tmp_path), prefix="table")

        assert len(output_files) == len(tables)
        for file_path in output_files:
            assert Path(file_path).exists()

    def test_no_table_detected(self, document_without_table):
        """Test document with no tables"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(document_without_table)

        assert len(tables) == 0

    def test_table_with_numeric_data(self, simple_table_text):
        """Test that numeric data is preserved correctly"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(simple_table_text)

        table = tables[0]
        # Check that numeric values are in the data
        first_row = table['rows'][0]
        assert '999' in first_row or 999 in first_row

    def test_table_to_dataframe(self, simple_table_text):
        """Test converting table to pandas DataFrame"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(simple_table_text)

        df = extractor.to_dataframe(tables[0])

        assert df is not None
        assert len(df) == 3  # 3 rows
        assert len(df.columns) == 3  # 3 columns
        assert 'Product' in df.columns

    def test_extract_tables_returns_metadata(self, simple_table_text):
        """Test that extracted tables include metadata"""
        extractor = TableExtractor()
        tables = extractor.extract_tables(simple_table_text)

        table = tables[0]
        assert 'headers' in table
        assert 'rows' in table
        assert 'metadata' in table

        metadata = table['metadata']
        assert 'row_count' in metadata
        assert 'column_count' in metadata

    def test_handle_empty_cells(self):
        """Test handling tables with empty cells"""
        text = """
        Name    Age    City
        Alice   30
        Bob            Chicago
                25     Boston
        """
        extractor = TableExtractor()
        tables = extractor.extract_tables(text)

        assert len(tables) == 1
        # Should handle empty cells gracefully

    def test_handle_irregular_columns(self):
        """Test handling tables with irregular column counts"""
        text = """
        Col1    Col2    Col3
        A       B       C
        D       E
        F       G       H       I
        """
        extractor = TableExtractor()
        tables = extractor.extract_tables(text)

        # Should either normalize or handle irregular rows
        assert len(tables) >= 0  # Should not crash

    def test_get_supported_formats(self):
        """Test getting list of supported table formats"""
        extractor = TableExtractor()
        formats = extractor.get_supported_formats()

        assert 'aligned' in formats  # Space-aligned
        assert 'pipe' in formats     # Pipe-delimited
        assert 'tab' in formats      # Tab-delimited

    def test_extract_with_custom_delimiter(self):
        """Test extracting table with custom delimiter"""
        text = "Name;Age;City\nAlice;30;NYC\nBob;25;LA"
        extractor = TableExtractor()
        tables = extractor.extract_tables(text, delimiter=';')

        assert len(tables) == 1
        assert len(tables[0]['headers']) == 3

    def test_table_detection_confidence(self, simple_table_text, document_without_table):
        """Test confidence score for table detection"""
        extractor = TableExtractor()

        # Should detect table with high confidence
        tables1 = extractor.extract_tables(simple_table_text)
        if tables1:
            assert tables1[0]['metadata']['confidence'] > 0.5

        # Should not detect table or have low confidence
        tables2 = extractor.extract_tables(document_without_table)
        assert len(tables2) == 0