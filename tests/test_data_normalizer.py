"""
Tests for data normalizer.
"""

import pytest
import pandas as pd
import numpy as np

from app.file_processor import DataNormalizer


class TestDataNormalizer:
    """Test cases for data normalizer."""

    @pytest.fixture
    def sample_df(self):
        """Create sample DataFrame for testing."""
        return pd.DataFrame({
            "date": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "amount": ["$1,000", "$2,500.50", "€3,000"],
            "name": ["  John  ", "JANE", "bob"],
            "value": [100, 200, 300],
        })

    def test_normalize_dates(self, sample_df):
        """Test date normalization."""
        result = DataNormalizer.normalize_dates(
            sample_df,
            date_columns=["date"],
            target_format="%Y-%m-%d",
        )

        assert result["date"].tolist() == ["2024-01-01", "2024-01-02", "2024-01-03"]

    def test_normalize_amounts(self, sample_df):
        """Test amount normalization."""
        result = DataNormalizer.normalize_amounts(
            sample_df,
            amount_columns=["amount"],
            remove_currency=True,
        )

        assert result["amount"].tolist() == [1000.0, 2500.50, 3000.0]

    def test_normalize_text(self, sample_df):
        """Test text normalization."""
        result = DataNormalizer.normalize_text(
            sample_df,
            text_columns=["name"],
            lowercase=True,
            strip_whitespace=True,
        )

        assert result["name"].tolist() == ["john", "jane", "bob"]

    def test_remove_duplicates(self):
        """Test duplicate removal."""
        df = pd.DataFrame({
            "name": ["John", "Jane", "John", "Bob"],
            "age": [30, 25, 30, 35],
        })

        result = DataNormalizer.remove_duplicates(df)

        assert len(result) == 3  # One duplicate removed

    def test_fill_missing_values(self):
        """Test filling missing values."""
        df = pd.DataFrame({
            "value": [1, np.nan, 3, np.nan, 5],
        })

        result = DataNormalizer.fill_missing_values(df, strategy="mean")

        # Mean of [1, 3, 5] = 3
        assert result["value"].isna().sum() == 0
        assert result["value"].tolist()[1] == 3.0

    def test_auto_normalize(self):
        """Test automatic normalization."""
        df = pd.DataFrame({
            "name": ["  John  ", "JANE"],
            "amount": ["$100", "$200"],
            "date": ["2024-01-01", "2024-01-02"],
        })

        result = DataNormalizer.auto_normalize(df)

        # Should auto-detect and normalize amounts and dates
        assert result["amount"].dtype in [np.float64, np.int64]
        assert "2024-01-01" in result["date"].values
