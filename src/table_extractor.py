"""
Table Extractor Module
Detects and extracts tables from text documents and exports to CSV
"""

import re
import csv
from typing import List, Dict, Optional, Union, Any
from pathlib import Path
import pandas as pd


class TableExtractor:
    """
    Extracts tables from text documents and exports to CSV
    Supports multiple table formats: aligned, pipe-delimited, tab-delimited
    """

    def __init__(self):
        """Initialize TableExtractor"""
        pass

    def extract_tables(
        self,
        text: str,
        delimiter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Extract all tables from text

        Args:
            text: Input text containing tables
            delimiter: Optional custom delimiter (e.g., ';', ',')

        Returns:
            List of table dictionaries with headers, rows, and metadata
        """
        tables = []

        # Try different detection methods
        if delimiter:
            # Custom delimiter
            table = self._extract_delimited_table(text, delimiter)
            if table:
                tables.append(table)
        else:
            # Try pipe-delimited
            pipe_tables = self._extract_pipe_tables(text)
            tables.extend(pipe_tables)

            # Try tab-delimited
            if not tables:
                tab_tables = self._extract_tab_tables(text)
                tables.extend(tab_tables)

            # Try space-aligned
            if not tables:
                aligned_tables = self._extract_aligned_tables(text)
                tables.extend(aligned_tables)

        return tables

    def _extract_pipe_tables(self, text: str) -> List[Dict]:
        """Extract pipe-delimited tables (markdown style)"""
        tables = []
        lines = text.strip().split('\n')

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Check if line looks like a pipe table row
            if '|' in line and line.count('|') >= 2:
                # Found potential table start
                table_lines = []
                j = i

                # Collect all consecutive pipe lines
                while j < len(lines) and '|' in lines[j]:
                    table_lines.append(lines[j].strip())
                    j += 1

                if len(table_lines) >= 2:  # At least header + 1 row
                    table = self._parse_pipe_table(table_lines)
                    if table:
                        tables.append(table)

                i = j
            else:
                i += 1

        return tables

    def _parse_pipe_table(self, lines: List[str]) -> Optional[Dict]:
        """Parse pipe-delimited table lines"""
        if not lines:
            return None

        # Parse header
        header_line = lines[0]
        headers = [h.strip() for h in header_line.split('|') if h.strip()]

        # Parse rows (skip separator line if present)
        rows = []
        for line in lines[1:]:
            # Skip separator lines (like |---|---|)
            if re.match(r'^[\s\|\-:]+$', line):
                continue

            cells = [c.strip() for c in line.split('|') if c.strip() or c == '']
            if len(cells) > 0:
                # Pad or truncate to match header length
                while len(cells) < len(headers):
                    cells.append('')
                rows.append(cells[:len(headers)])

        if not rows:
            return None

        return {
            'headers': headers,
            'rows': rows,
            'metadata': {
                'row_count': len(rows),
                'column_count': len(headers),
                'format': 'pipe',
                'confidence': 0.9
            }
        }

    def _extract_tab_tables(self, text: str) -> List[Dict]:
        """Extract tab-delimited tables"""
        tables = []
        lines = text.strip().split('\n')

        # Check if text is tab-delimited
        tab_lines = [line for line in lines if '\t' in line]

        if len(tab_lines) >= 2:  # At least header + 1 row
            table = self._parse_delimited_table(tab_lines, '\t')
            if table:
                table['metadata']['format'] = 'tab'
                tables.append(table)

        return tables

    def _extract_delimited_table(self, text: str, delimiter: str) -> Optional[Dict]:
        """Extract table with custom delimiter"""
        lines = text.strip().split('\n')
        delimited_lines = [line for line in lines if delimiter in line]

        if len(delimited_lines) >= 2:
            table = self._parse_delimited_table(delimited_lines, delimiter)
            if table:
                table['metadata']['format'] = 'custom'
                return table

        return None

    def _parse_delimited_table(self, lines: List[str], delimiter: str) -> Optional[Dict]:
        """Parse delimited table"""
        if not lines:
            return None

        # Parse header
        headers = [h.strip() for h in lines[0].split(delimiter)]

        # Parse rows
        rows = []
        for line in lines[1:]:
            cells = [c.strip() for c in line.split(delimiter)]
            # Pad to match header length
            while len(cells) < len(headers):
                cells.append('')
            rows.append(cells[:len(headers)])

        return {
            'headers': headers,
            'rows': rows,
            'metadata': {
                'row_count': len(rows),
                'column_count': len(headers),
                'confidence': 0.85
            }
        }

    def _extract_aligned_tables(self, text: str) -> List[Dict]:
        """Extract space-aligned tables"""
        tables = []
        lines = text.strip().split('\n')

        i = 0
        while i < len(lines):
            # Look for potential table header (line with multiple words separated by spaces)
            line = lines[i].strip()

            if self._looks_like_table_row(line):
                # Found potential table
                table_lines = [line]
                j = i + 1

                # Collect subsequent table-like lines
                while j < len(lines):
                    next_line = lines[j].strip()
                    if next_line and self._looks_like_table_row(next_line):
                        table_lines.append(next_line)
                        j += 1
                    elif not next_line:
                        # Empty line might end table
                        break
                    else:
                        break

                if len(table_lines) >= 2:  # At least header + 1 row
                    table = self._parse_aligned_table(table_lines)
                    if table:
                        tables.append(table)

                i = j
            else:
                i += 1

        return tables

    def _looks_like_table_row(self, line: str) -> bool:
        """Check if a line looks like a table row"""
        if not line:
            return False

        # Split by multiple spaces
        parts = re.split(r'\s{2,}', line)

        # Should have at least 2 columns
        if len(parts) < 2:
            return False

        # Most parts should be single words or numbers
        return True

    def _parse_aligned_table(self, lines: List[str]) -> Optional[Dict]:
        """Parse space-aligned table"""
        if not lines:
            return None

        # Try to detect column positions from first line (header)
        header_line = lines[0]

        # Split by multiple spaces
        headers = [h.strip() for h in re.split(r'\s{2,}', header_line) if h.strip()]

        if len(headers) < 2:
            return None

        # Parse rows
        rows = []
        for line in lines[1:]:
            cells = [c.strip() for c in re.split(r'\s{2,}', line) if c.strip() or True]
            cells = [c for c in cells if c]  # Remove empty

            # Pad to match header length
            while len(cells) < len(headers):
                cells.append('')

            if len(cells) > 0:
                rows.append(cells[:len(headers)])

        if not rows:
            return None

        return {
            'headers': headers,
            'rows': rows,
            'metadata': {
                'row_count': len(rows),
                'column_count': len(headers),
                'format': 'aligned',
                'confidence': 0.7
            }
        }

    def export_to_csv(self, table: Dict, output_path: str) -> None:
        """
        Export a single table to CSV file

        Args:
            table: Table dictionary with headers and rows
            output_path: Path to output CSV file
        """
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Write header
            writer.writerow(table['headers'])

            # Write rows
            writer.writerows(table['rows'])

    def export_all_tables(
        self,
        tables: List[Dict],
        output_dir: str,
        prefix: str = "table"
    ) -> List[str]:
        """
        Export all tables to separate CSV files

        Args:
            tables: List of table dictionaries
            output_dir: Directory for output files
            prefix: Prefix for output filenames

        Returns:
            List of output file paths
        """
        output_dir_path = Path(output_dir)
        output_dir_path.mkdir(parents=True, exist_ok=True)

        output_files = []

        for idx, table in enumerate(tables):
            filename = f"{prefix}_{idx + 1}.csv"
            output_path = output_dir_path / filename
            self.export_to_csv(table, str(output_path))
            output_files.append(str(output_path))

        return output_files

    def to_dataframe(self, table: Dict) -> pd.DataFrame:
        """
        Convert table to pandas DataFrame

        Args:
            table: Table dictionary

        Returns:
            pandas DataFrame
        """
        return pd.DataFrame(table['rows'], columns=table['headers'])

    @staticmethod
    def get_supported_formats() -> List[str]:
        """
        Get list of supported table formats

        Returns:
            List of format names
        """
        return ['aligned', 'pipe', 'tab', 'custom']

    def __repr__(self) -> str:
        """String representation"""
        return f"TableExtractor(formats={', '.join(self.get_supported_formats())})"