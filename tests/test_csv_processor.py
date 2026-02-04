"""
Tests for CSV processor.
"""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import os

from app.file_processor import CSVProcessor, ProcessingError


class TestCSVProcessor:
    """Test cases for CSV processor."""

    @pytest.fixture
    def temp_csv(self, tmp_path):
        """Create a temporary CSV file for testing."""
        csv_file = tmp_path / "test.csv"
        data = "name,age,salary\nJohn,30,50000\nJane,25,60000\nBob,35,55000"
        csv_file.write_text(data, encoding="utf-8")
        return csv_file

    @pytest.fixture
    def malformed_csv(self, tmp_path):
        """Create a malformed CSV file."""
        csv_file = tmp_path / "malformed.csv"
        data = "name,age,salary\nJohn,30\nJane,25,60000,extra\nBob,35,55000"
        csv_file.write_text(data, encoding="utf-8")
        return csv_file

    @pytest.fixture
    def empty_csv(self, tmp_path):
        """Create an empty CSV file."""
        csv_file = tmp_path / "empty.csv"
        data = "name,age,salary"
        csv_file.write_text(data, encoding="utf-8")
        return csv_file

    def test_valid_csv_processing(self, temp_csv):
        """Test processing a valid CSV file."""
        processor = CSVProcessor(temp_csv)
        df = processor.process()

        assert len(df) == 3
        assert list(df.columns) == ["name", "age", "salary"]
        assert df["name"].tolist() == ["John", "Jane", "Bob"]

    def test_csv_with_expected_columns(self, temp_csv):
        """Test CSV processing with column validation."""
        processor = CSVProcessor(temp_csv, expected_columns=["name", "age", "salary"])
        df = processor.process()

        assert len(df) == 3

    def test_csv_missing_columns(self, temp_csv):
        """Test CSV with missing expected columns raises error."""
        processor = CSVProcessor(temp_csv, expected_columns=["name", "age", "salary", "department"])

        with pytest.raises(ProcessingError, match="Missing required columns"):
            processor.process()

    def test_empty_csv(self, empty_csv):
        """Test empty CSV file raises error."""
        processor = CSVProcessor(empty_csv)

        with pytest.raises(ProcessingError, match="contains no data"):
            processor.process()

    def test_nonexistent_file(self):
        """Test processing nonexistent file raises error."""
        with pytest.raises(ProcessingError, match="File not found"):
            processor = CSVProcessor(Path("nonexistent.csv"))

    def test_wrong_extension(self, tmp_path):
        """Test file with wrong extension raises error."""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("test")

        with pytest.raises(ProcessingError, match="Unsupported file extension"):
            processor = CSVProcessor(txt_file)

    def test_encoding_handling(self, tmp_path):
        """Test CSV with different encoding."""
        csv_file = tmp_path / "latin1.csv"
        data = "name,value\nTest,café"
        csv_file.write_text(data, encoding="latin-1")

        processor = CSVProcessor(csv_file)
        df = processor.process()

        assert len(df) == 1
