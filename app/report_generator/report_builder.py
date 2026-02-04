"""
Report builder for aggregating and preparing data for reports.

Provides summary statistics and data aggregation.
"""

import pandas as pd
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class ReportBuilder:
    """Builds reports from processed data."""

    def __init__(self, data: pd.DataFrame):
        """
        Initialize report builder.

        Args:
            data: DataFrame with processed data
        """
        self.data = data
        self.report_date = datetime.now()

    def get_summary_statistics(self) -> dict:
        """
        Calculate summary statistics from data.

        Returns:
            Dictionary with summary statistics
        """
        stats = {
            "total_records": len(self.data),
            "total_columns": len(self.data.columns),
            "generated_at": self.report_date.strftime("%Y-%m-%d %H:%M:%S"),
        }

        # Add numeric column statistics
        numeric_cols = self.data.select_dtypes(include=["number"]).columns
        for col in numeric_cols:
            col_stats = {
                "sum": float(self.data[col].sum()),
                "mean": float(self.data[col].mean()),
                "median": float(self.data[col].median()),
                "min": float(self.data[col].min()),
                "max": float(self.data[col].max()),
                "std": float(self.data[col].std()),
            }
            stats[f"{col}_stats"] = col_stats

        logger.info(f"Calculated statistics for {len(numeric_cols)} numeric columns")
        return stats

    def group_by_date(
        self,
        date_column: str,
        frequency: str = "D",
        agg_func: dict = None,
    ) -> pd.DataFrame:
        """
        Group data by date periods.

        Args:
            date_column: Column name containing dates
            frequency: Pandas frequency string ('D'=daily, 'W'=weekly, 'M'=monthly)
            agg_func: Aggregation functions (default: count)

        Returns:
            DataFrame grouped by date
        """
        if date_column not in self.data.columns:
            logger.warning(f"Date column '{date_column}' not found")
            return pd.DataFrame()

        try:
            # Ensure date column is datetime
            df = self.data.copy()
            df[date_column] = pd.to_datetime(df[date_column], errors="coerce")

            # Remove rows with invalid dates
            df = df.dropna(subset=[date_column])

            if df.empty:
                logger.warning("No valid dates found for grouping")
                return pd.DataFrame()

            # Set date as index and group
            df = df.set_index(date_column)

            # Default aggregation: count
            if agg_func is None:
                grouped = df.groupby(pd.Grouper(freq=frequency)).size()
                grouped = grouped.to_frame(name="count")
            else:
                grouped = df.groupby(pd.Grouper(freq=frequency)).agg(agg_func)

            logger.info(f"Grouped data by {frequency} frequency: {len(grouped)} periods")
            return grouped.reset_index()

        except Exception as e:
            logger.error(f"Failed to group by date: {e}")
            return pd.DataFrame()

    def create_summary_report(self) -> pd.DataFrame:
        """
        Create a summary report DataFrame.

        Returns:
            DataFrame with summary information
        """
        summary_data = []

        # Overall summary
        summary_data.append({
            "Metric": "Total Records",
            "Value": len(self.data),
        })

        summary_data.append({
            "Metric": "Total Columns",
            "Value": len(self.data.columns),
        })

        # Numeric column summaries
        numeric_cols = self.data.select_dtypes(include=["number"]).columns
        for col in numeric_cols:
            summary_data.extend([
                {"Metric": f"{col} - Total", "Value": f"{self.data[col].sum():.2f}"},
                {"Metric": f"{col} - Average", "Value": f"{self.data[col].mean():.2f}"},
                {"Metric": f"{col} - Min", "Value": f"{self.data[col].min():.2f}"},
                {"Metric": f"{col} - Max", "Value": f"{self.data[col].max():.2f}"},
            ])

        # Text column value counts (top 5 for each)
        text_cols = self.data.select_dtypes(include=["object"]).columns
        for col in text_cols[:3]:  # Limit to first 3 text columns
            value_counts = self.data[col].value_counts().head(5)
            for value, count in value_counts.items():
                summary_data.append({
                    "Metric": f"{col} - '{value}'",
                    "Value": count,
                })

        return pd.DataFrame(summary_data)

    def filter_by_date_range(
        self,
        date_column: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Filter data by date range.

        Args:
            date_column: Column name containing dates
            start_date: Start date (ISO format)
            end_date: End date (ISO format)

        Returns:
            Filtered DataFrame
        """
        if date_column not in self.data.columns:
            logger.warning(f"Date column '{date_column}' not found")
            return self.data

        try:
            df = self.data.copy()
            df[date_column] = pd.to_datetime(df[date_column], errors="coerce")

            if start_date:
                start_dt = pd.to_datetime(start_date)
                df = df[df[date_column] >= start_dt]

            if end_date:
                end_dt = pd.to_datetime(end_date)
                df = df[df[date_column] <= end_dt]

            logger.info(f"Filtered data: {len(df)} records in date range")
            return df

        except Exception as e:
            logger.error(f"Failed to filter by date range: {e}")
            return self.data

    def get_top_records(self, sort_by: str, n: int = 10, ascending: bool = False) -> pd.DataFrame:
        """
        Get top N records sorted by a column.

        Args:
            sort_by: Column to sort by
            n: Number of records to return
            ascending: Sort order (False = descending, True = ascending)

        Returns:
            DataFrame with top records
        """
        if sort_by not in self.data.columns:
            logger.warning(f"Sort column '{sort_by}' not found")
            return self.data.head(n)

        return self.data.sort_values(by=sort_by, ascending=ascending).head(n)
