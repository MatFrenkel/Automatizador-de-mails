"""
Excel file processor.

Handles Excel (.xlsx) file parsing.
"""

from pathlib import Path
import pandas as pd
import logging

from .base_processor import BaseProcessor, ProcessingError

logger = logging.getLogger(__name__)


class ExcelProcessor(BaseProcessor):
    """Processor for Excel files."""

    SUPPORTED_EXTENSIONS = [".xlsx", ".xls"]

    def __init__(
        self,
        filepath: Path,
        expected_columns: list[str] = None,
        sheet_name: int | str = 0,
    ):
        """
        Initialize Excel processor.

        Args:
            filepath: Path to Excel file
            expected_columns: Optional list of expected column names
            sheet_name: Sheet to read (0 = first sheet, or sheet name)
        """
        super().__init__(filepath)
        self.expected_columns = expected_columns or []
        self.sheet_name = sheet_name

    def process(self) -> pd.DataFrame:
        """
        Process Excel file.

        Returns:
            pandas DataFrame with Excel data

        Raises:
            ProcessingError: If processing fails
        """
        try:
            df = pd.read_excel(
                self.filepath,
                sheet_name=self.sheet_name,
                na_values=["", "NA", "N/A", "null", "NULL"],
            )

            # Handle multi-index or empty first rows
            if df.empty or df.columns[0].startswith("Unnamed"):
                logger.warning(f"Detected potential header issues in {self.filepath.name}")

        except ValueError as e:
            # Sheet not found
            raise ProcessingError(f"Sheet '{self.sheet_name}' not found: {e}")
        except Exception as e:
            raise ProcessingError(f"Failed to read Excel file: {e}")

        # Validate
        self.validate_not_empty(df)
        if self.expected_columns:
            self.validate_columns(df, self.expected_columns)

        self.log_processing_info(df)
        return df

    def get_sheet_names(self) -> list[str]:
        """
        Get all sheet names from Excel file.

        Returns:
            List of sheet names
        """
        try:
            excel_file = pd.ExcelFile(self.filepath)
            return excel_file.sheet_names
        except Exception as e:
            logger.error(f"Failed to get sheet names: {e}")
            return []
