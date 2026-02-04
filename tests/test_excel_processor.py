"""
Tests for Excel processor.
"""

import pytest
import pandas as pd
from pathlib import Path
from openpyxl import Workbook

from app.file_processor import ExcelProcessor, ProcessingError


class TestExcelProcessor:
    """Test cases for Excel processor."""

    @pytest.fixture
    def temp_excel(self, tmp_path):
        """Create a temporary Excel file for testing."""
        excel_file = tmp_path / "test.xlsx"

        # Create workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Sheet1"

        # Add headers
        ws.append(["name", "age", "salary"])

        # Add data
        ws.append(["John", 30, 50000])
        ws.append(["Jane", 25, 60000])
        ws.append(["Bob", 35, 55000])

        wb.save(excel_file)
        return excel_file

    @pytest.fixture
    def empty_excel(self, tmp_path):
        """Create an empty Excel file."""
        excel_file = tmp_path / "empty.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.append(["name", "age", "salary"])

        wb.save(excel_file)
        return excel_file

    def test_valid_excel_processing(self, temp_excel):
        """Test processing a valid Excel file."""
        processor = ExcelProcessor(temp_excel)
        df = processor.process()

        assert len(df) == 3
        assert list(df.columns) == ["name", "age", "salary"]
        assert df["name"].tolist() == ["John", "Jane", "Bob"]

    def test_excel_with_expected_columns(self, temp_excel):
        """Test Excel processing with column validation."""
        processor = ExcelProcessor(temp_excel, expected_columns=["name", "age", "salary"])
        df = processor.process()

        assert len(df) == 3

    def test_excel_missing_columns(self, temp_excel):
        """Test Excel with missing expected columns raises error."""
        processor = ExcelProcessor(temp_excel, expected_columns=["name", "age", "department"])

        with pytest.raises(ProcessingError, match="Missing required columns"):
            processor.process()

    def test_empty_excel(self, empty_excel):
        """Test empty Excel file raises error."""
        processor = ExcelProcessor(empty_excel)

        with pytest.raises(ProcessingError, match="contains no data"):
            processor.process()

    def test_nonexistent_file(self):
        """Test processing nonexistent file raises error."""
        with pytest.raises(ProcessingError, match="File not found"):
            processor = ExcelProcessor(Path("nonexistent.xlsx"))

    def test_get_sheet_names(self, temp_excel):
        """Test getting sheet names from Excel file."""
        processor = ExcelProcessor(temp_excel)
        sheet_names = processor.get_sheet_names()

        assert "Sheet1" in sheet_names
