"""
Base processor class for file processing.

Defines common interface and validation methods.
"""

from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class ProcessingError(Exception):
    """Raised when file processing fails."""
    pass


class BaseProcessor(ABC):
    """Abstract base class for file processors."""

    SUPPORTED_EXTENSIONS: list[str] = []

    def __init__(self, filepath: Path):
        """
        Initialize processor.

        Args:
            filepath: Path to file to process
        """
        self.filepath = filepath
        self.validate_file()

    def validate_file(self):
        """
        Validate that file exists and has supported extension.

        Raises:
            ProcessingError: If file is invalid
        """
        if not self.filepath.exists():
            raise ProcessingError(f"File not found: {self.filepath}")

        if not self.filepath.is_file():
            raise ProcessingError(f"Path is not a file: {self.filepath}")

        extension = self.filepath.suffix.lower()
        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ProcessingError(
                f"Unsupported file extension '{extension}'. "
                f"Supported: {', '.join(self.SUPPORTED_EXTENSIONS)}"
            )

    @abstractmethod
    def process(self) -> pd.DataFrame:
        """
        Process file and return DataFrame.

        Returns:
            pandas DataFrame with processed data

        Raises:
            ProcessingError: If processing fails
        """
        pass

    def validate_columns(self, df: pd.DataFrame, expected_columns: list[str]) -> bool:
        """
        Validate that DataFrame has expected columns.

        Args:
            df: DataFrame to validate
            expected_columns: List of expected column names (if empty, skip validation)

        Returns:
            True if valid

        Raises:
            ProcessingError: If columns don't match
        """
        if not expected_columns:
            return True

        missing_columns = set(expected_columns) - set(df.columns)
        if missing_columns:
            raise ProcessingError(
                f"Missing required columns: {', '.join(missing_columns)}. "
                f"Found columns: {', '.join(df.columns)}"
            )

        return True

    def validate_not_empty(self, df: pd.DataFrame) -> bool:
        """
        Validate that DataFrame is not empty.

        Args:
            df: DataFrame to validate

        Returns:
            True if not empty

        Raises:
            ProcessingError: If DataFrame is empty
        """
        if df.empty:
            raise ProcessingError(f"File contains no data: {self.filepath}")
        return True

    def log_processing_info(self, df: pd.DataFrame):
        """
        Log processing information.

        Args:
            df: Processed DataFrame
        """
        logger.info(
            f"Processed {self.filepath.name}: "
            f"{len(df)} rows, {len(df.columns)} columns"
        )
        logger.debug(f"Columns: {', '.join(df.columns)}")
