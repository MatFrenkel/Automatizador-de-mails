"""
Tests for report builder.
"""

import pytest
import pandas as pd
from datetime import datetime

from app.report_generator import ReportBuilder


class TestReportBuilder:
    """Test cases for report builder."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing."""
        return pd.DataFrame({
            "date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-08"]),
            "category": ["A", "B", "A", "B"],
            "amount": [100, 200, 150, 250],
            "count": [1, 2, 1, 3],
        })

    def test_get_summary_statistics(self, sample_data):
        """Test summary statistics calculation."""
        builder = ReportBuilder(sample_data)
        stats = builder.get_summary_statistics()

        assert stats["total_records"] == 4
        assert stats["total_columns"] == 4
        assert "amount_stats" in stats
        assert stats["amount_stats"]["sum"] == 700.0
        assert stats["amount_stats"]["mean"] == 175.0

    def test_group_by_date_daily(self, sample_data):
        """Test grouping by daily frequency."""
        builder = ReportBuilder(sample_data)
        grouped = builder.group_by_date("date", frequency="D")

        assert len(grouped) == 7  # 7 days from Jan 1 to Jan 8

    def test_group_by_date_weekly(self, sample_data):
        """Test grouping by weekly frequency."""
        builder = ReportBuilder(sample_data)
        grouped = builder.group_by_date("date", frequency="W")

        assert len(grouped) >= 1

    def test_create_summary_report(self, sample_data):
        """Test summary report creation."""
        builder = ReportBuilder(sample_data)
        summary = builder.create_summary_report()

        assert not summary.empty
        assert "Metric" in summary.columns
        assert "Value" in summary.columns

    def test_filter_by_date_range(self, sample_data):
        """Test filtering by date range."""
        builder = ReportBuilder(sample_data)
        filtered = builder.filter_by_date_range(
            "date",
            start_date="2024-01-02",
            end_date="2024-01-03",
        )

        assert len(filtered) == 2

    def test_get_top_records(self, sample_data):
        """Test getting top records."""
        builder = ReportBuilder(sample_data)
        top = builder.get_top_records("amount", n=2, ascending=False)

        assert len(top) == 2
        assert top.iloc[0]["amount"] == 250  # Highest amount first

    def test_empty_dataframe(self):
        """Test with empty DataFrame."""
        builder = ReportBuilder(pd.DataFrame())
        stats = builder.get_summary_statistics()

        assert stats["total_records"] == 0
