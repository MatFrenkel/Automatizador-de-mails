"""
PDF file processor.

Handles basic table extraction from PDF files.
"""

from pathlib import Path
import pandas as pd
import pdfplumber
import logging

from .base_processor import BaseProcessor, ProcessingError

logger = logging.getLogger(__name__)


class PDFProcessor(BaseProcessor):
    """Processor for PDF files with tables."""

    SUPPORTED_EXTENSIONS = [".pdf"]

    def __init__(self, filepath: Path, expected_columns: list[str] = None):
        """
        Initialize PDF processor.

        Args:
            filepath: Path to PDF file
            expected_columns: Optional list of expected column names
        """
        super().__init__(filepath)
        self.expected_columns = expected_columns or []

    def process(self) -> pd.DataFrame:
        """
        Process PDF file and extract tables.

        Returns:
            pandas DataFrame with combined table data

        Raises:
            ProcessingError: If processing fails
        """
        try:
            with pdfplumber.open(self.filepath) as pdf:
                all_tables = []

                # Extract tables from all pages
                for page_num, page in enumerate(pdf.pages, start=1):
                    tables = page.extract_tables()

                    if not tables:
                        logger.debug(f"No tables found on page {page_num}")
                        continue

                    for table_num, table in enumerate(tables, start=1):
                        if not table or len(table) < 2:  # Need header + at least one row
                            continue

                        # Convert to DataFrame
                        df = pd.DataFrame(table[1:], columns=table[0])

                        # Clean column names
                        df.columns = df.columns.str.strip()

                        all_tables.append(df)
                        logger.debug(
                            f"Extracted table {table_num} from page {page_num}: "
                            f"{len(df)} rows, {len(df.columns)} columns"
                        )

                if not all_tables:
                    logger.warning(f"No tables found in PDF: {self.filepath}")
                    return None

                # Combine all tables
                if len(all_tables) == 1:
                    combined_df = all_tables[0]
                else:
                    # Try to concatenate tables with same columns
                    try:
                        combined_df = pd.concat(all_tables, ignore_index=True)
                    except Exception as e:
                        logger.warning(f"Failed to combine tables: {e}. Using first table only.")
                        combined_df = all_tables[0]

        except Exception as e:
            raise ProcessingError(f"Failed to read PDF file: {e}")

        # Validate
        self.validate_not_empty(combined_df)
        if self.expected_columns:
            self.validate_columns(combined_df, self.expected_columns)

        self.log_processing_info(combined_df)
        return combined_df
