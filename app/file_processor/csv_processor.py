"""
CSV file processor.

Handles CSV file parsing with encoding detection.
"""

from pathlib import Path
import pandas as pd
import logging

from .base_processor import BaseProcessor, ProcessingError

logger = logging.getLogger(__name__)


class CSVProcessor(BaseProcessor):
    """Processor for CSV files."""

    SUPPORTED_EXTENSIONS = [".csv"]

    def __init__(self, filepath: Path, expected_columns: list[str] = None):
        """
        Initialize CSV processor.

        Args:
            filepath: Path to CSV file
            expected_columns: Optional list of expected column names
        """
        super().__init__(filepath)
        self.expected_columns = expected_columns or []

    def process(self) -> pd.DataFrame:
        """
        Process CSV file.

        Returns:
            pandas DataFrame with CSV data

        Raises:
            ProcessingError: If processing fails
        """
        try:
            # Try UTF-8 first
            df = self._read_csv("utf-8")
        except UnicodeDecodeError:
            logger.warning(f"UTF-8 decoding failed for {self.filepath.name}, trying Latin-1")
            try:
                df = self._read_csv("latin-1")
            except Exception as e:
                raise ProcessingError(f"Failed to read CSV with multiple encodings: {e}")
        except Exception as e:
            raise ProcessingError(f"Failed to read CSV file: {e}")

        # Validate
        self.validate_not_empty(df)
        if self.expected_columns:
            self.validate_columns(df, self.expected_columns)

        self.log_processing_info(df)
        return df

    def _read_csv(self, encoding: str) -> pd.DataFrame:
        """
        Read CSV file with specific encoding.

        Args:
            encoding: Character encoding to use

        Returns:
            pandas DataFrame
        """
        return pd.read_csv(
            self.filepath,
            encoding=encoding,
            skipinitialspace=True,
            na_values=["", "NA", "N/A", "null", "NULL"],
        )
