"""
Data normalization utilities.

Provides functions for cleaning and normalizing data.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging
import re

logger = logging.getLogger(__name__)


class DataNormalizer:
    """Utility class for data normalization."""

    @staticmethod
    def normalize_dates(
        df: pd.DataFrame,
        date_columns: list[str],
        target_format: str = "%Y-%m-%d",
    ) -> pd.DataFrame:
        """
        Normalize date columns to consistent format.

        Args:
            df: DataFrame to normalize
            date_columns: List of column names containing dates
            target_format: Target date format string

        Returns:
            DataFrame with normalized dates
        """
        df = df.copy()

        for col in date_columns:
            if col not in df.columns:
                logger.warning(f"Date column '{col}' not found in DataFrame")
                continue

            try:
                # Try to parse dates (pandas infers format)
                df[col] = pd.to_datetime(df[col], errors="coerce")

                # Format as string
                df[col] = df[col].dt.strftime(target_format)

                # Count invalid dates
                invalid_count = df[col].isna().sum()
                if invalid_count > 0:
                    logger.warning(f"Failed to parse {invalid_count} dates in column '{col}'")

            except Exception as e:
                logger.error(f"Failed to normalize dates in column '{col}': {e}")

        return df

    @staticmethod
    def normalize_amounts(
        df: pd.DataFrame,
        amount_columns: list[str],
        remove_currency: bool = True,
    ) -> pd.DataFrame:
        """
        Normalize numeric amount columns.

        Args:
            df: DataFrame to normalize
            amount_columns: List of column names containing amounts
            remove_currency: Whether to remove currency symbols

        Returns:
            DataFrame with normalized amounts
        """
        df = df.copy()

        for col in amount_columns:
            if col not in df.columns:
                logger.warning(f"Amount column '{col}' not found in DataFrame")
                continue

            try:
                if remove_currency:
                    # Remove common currency symbols and separators
                    df[col] = df[col].astype(str).str.replace(r"[$€£¥,]", "", regex=True)

                # Convert to numeric
                df[col] = pd.to_numeric(df[col], errors="coerce")

                # Count invalid amounts
                invalid_count = df[col].isna().sum()
                if invalid_count > 0:
                    logger.warning(f"Failed to parse {invalid_count} amounts in column '{col}'")

            except Exception as e:
                logger.error(f"Failed to normalize amounts in column '{col}': {e}")

        return df

    @staticmethod
    def normalize_text(
        df: pd.DataFrame,
        text_columns: list[str],
        lowercase: bool = False,
        strip_whitespace: bool = True,
    ) -> pd.DataFrame:
        """
        Normalize text columns.

        Args:
            df: DataFrame to normalize
            text_columns: List of column names containing text
            lowercase: Convert to lowercase
            strip_whitespace: Remove leading/trailing whitespace

        Returns:
            DataFrame with normalized text
        """
        df = df.copy()

        for col in text_columns:
            if col not in df.columns:
                logger.warning(f"Text column '{col}' not found in DataFrame")
                continue

            try:
                # Convert to string
                df[col] = df[col].astype(str)

                if strip_whitespace:
                    df[col] = df[col].str.strip()

                if lowercase:
                    df[col] = df[col].str.lower()

                # Replace 'nan' strings with actual NaN
                df[col] = df[col].replace(["nan", "None", ""], np.nan)

            except Exception as e:
                logger.error(f"Failed to normalize text in column '{col}': {e}")

        return df

    @staticmethod
    def remove_duplicates(df: pd.DataFrame, subset: list[str] = None) -> pd.DataFrame:
        """
        Remove duplicate rows.

        Args:
            df: DataFrame to deduplicate
            subset: Columns to consider for identifying duplicates (None = all columns)

        Returns:
            DataFrame with duplicates removed
        """
        original_count = len(df)
        df = df.drop_duplicates(subset=subset, keep="first")
        removed_count = original_count - len(df)

        if removed_count > 0:
            logger.info(f"Removed {removed_count} duplicate rows")

        return df

    @staticmethod
    def fill_missing_values(
        df: pd.DataFrame,
        strategy: str = "none",
        fill_value: any = None,
    ) -> pd.DataFrame:
        """
        Fill missing values.

        Args:
            df: DataFrame to fill
            strategy: Fill strategy ('none', 'forward', 'backward', 'mean', 'median', 'value')
            fill_value: Value to use when strategy is 'value'

        Returns:
            DataFrame with missing values filled
        """
        df = df.copy()
        missing_count = df.isna().sum().sum()

        if missing_count == 0:
            return df

        if strategy == "none":
            logger.debug(f"Keeping {missing_count} missing values as-is")
            return df
        elif strategy == "forward":
            df = df.fillna(method="ffill")
        elif strategy == "backward":
            df = df.fillna(method="bfill")
        elif strategy == "mean":
            # Only for numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
        elif strategy == "median":
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
        elif strategy == "value":
            df = df.fillna(fill_value)

        filled_count = missing_count - df.isna().sum().sum()
        logger.info(f"Filled {filled_count} missing values using strategy '{strategy}'")

        return df

    @staticmethod
    def auto_normalize(df: pd.DataFrame) -> pd.DataFrame:
        """
        Automatically normalize common data patterns.

        Args:
            df: DataFrame to normalize

        Returns:
            Normalized DataFrame
        """
        df = df.copy()

        # --- Ensure column names are strings and UNIQUE (avoids df[col] => DataFrame) ---
        df.columns = [str(c) if c is not None else "" for c in df.columns]

        seen = {}
        new_cols = []
        for c in df.columns:
            if c in seen:
                seen[c] += 1
                new_cols.append(f"{c}_{seen[c]}")
            else:
                seen[c] = 0
                new_cols.append(c)
        df.columns = new_cols

        def _as_series(col_name: str):
            obj = df[col_name]
            if isinstance(obj, pd.DataFrame):
                return obj.iloc[:, 0]
            return obj

        # Detect and normalize date columns
        date_columns = []
        for col in df.columns:
            series = _as_series(col)

            if series.dtype == "object":
                sample = series.dropna().head(5)
                if len(sample) > 0:
                    try:
                        pd.to_datetime(sample, errors="raise")
                        date_columns.append(col)
                    except Exception:
                        pass

        if date_columns:
            logger.info(f"Auto-detected date columns: {', '.join(date_columns)}")
            df = DataNormalizer.normalize_dates(df, date_columns)

        # Detect and normalize amount columns
        amount_columns = []
        for col in df.columns:
            col_lower = str(col).lower()
            series = _as_series(col)

            if any(keyword in col_lower for keyword in ["amount", "price", "cost", "total", "value"]):
                if series.dtype == "object":
                    amount_columns.append(col)

        if amount_columns:
            logger.info(f"Auto-detected amount columns: {', '.join(amount_columns)}")
            df = DataNormalizer.normalize_amounts(df, amount_columns)

        # Normalize all text columns
        text_columns = df.select_dtypes(include=["object"]).columns.tolist()
        if text_columns:
            df = DataNormalizer.normalize_text(df, text_columns, strip_whitespace=True)

        return df