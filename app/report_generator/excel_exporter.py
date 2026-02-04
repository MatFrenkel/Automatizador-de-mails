"""
Excel report exporter.

Generates formatted Excel reports.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
import logging
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)


class ExcelExporter:
    """Exports data to formatted Excel files."""

    def __init__(self, output_dir: Path):
        """
        Initialize Excel exporter.

        Args:
            output_dir: Directory to save Excel files
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(
        self,
        data: pd.DataFrame,
        summary_data: pd.DataFrame = None,
        filename: str = None,
        report_title: str = "AutoFlow Report",
    ) -> Path:
        """
        Export data to Excel with formatting.

        Args:
            data: Main data DataFrame
            summary_data: Optional summary DataFrame
            filename: Custom filename (auto-generated if None)
            report_title: Title for the report

        Returns:
            Path to created Excel file
        """
        # Generate filename if not provided
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"autoflow_report_{timestamp}.xlsx"

        if not filename.endswith(".xlsx"):
            filename += ".xlsx"

        filepath = self.output_dir / filename

        try:
            # Create workbook
            wb = Workbook()

            # Remove default sheet
            if "Sheet" in wb.sheetnames:
                wb.remove(wb["Sheet"])

            # Add summary sheet if provided
            if summary_data is not None and not summary_data.empty:
                self._create_summary_sheet(wb, summary_data, report_title)

            # Add data sheet
            self._create_data_sheet(wb, data, "Detailed Data")

            # Save workbook
            wb.save(filepath)
            logger.info(f"Excel report saved to: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Failed to create Excel report: {e}")
            raise

    def _create_summary_sheet(
        self,
        wb: Workbook,
        summary_data: pd.DataFrame,
        title: str,
    ):
        """Create formatted summary sheet."""
        ws = wb.create_sheet(title="Summary", index=0)

        # Add title
        ws["A1"] = title
        ws["A1"].font = Font(size=16, bold=True)
        ws["A1"].alignment = Alignment(horizontal="left")
        ws.merge_cells("A1:B1")

        # Add timestamp
        ws["A2"] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws["A2"].font = Font(size=10, italic=True)

        # Add summary data starting from row 4
        for r_idx, row in enumerate(dataframe_to_rows(summary_data, index=False, header=True), start=4):
            for c_idx, value in enumerate(row, start=1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)

                # Header row formatting
                if r_idx == 4:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                    cell.alignment = Alignment(horizontal="center")

        # Auto-adjust column widths
        for col_idx, column in enumerate(ws.columns, start=1):
            max_length = 0
            column_letter = get_column_letter(col_idx)

            for cell in column:
                value = cell.value
                if value is None:
                    continue
                max_length = max(max_length, len(str(value)))

            ws.column_dimensions[column_letter].width = min(max_length + 2, 60)

    def _create_data_sheet(
        self,
        wb: Workbook,
        data: pd.DataFrame,
        sheet_name: str,
    ):
        """Create formatted data sheet."""
        ws = wb.create_sheet(title=sheet_name)

        # Write data
        for r_idx, row in enumerate(dataframe_to_rows(data, index=False, header=True), start=1):
            for c_idx, value in enumerate(row, start=1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)

                # Header row formatting
                if r_idx == 1:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
                    cell.alignment = Alignment(horizontal="center")

                # Add borders
                thin_border = Border(
                    left=Side(style="thin"),
                    right=Side(style="thin"),
                    top=Side(style="thin"),
                    bottom=Side(style="thin"),
                )
                cell.border = thin_border

        # Auto-adjust column widths
        for col_idx, column in enumerate(ws.columns, start=1):
            max_length = 0
            column_letter = get_column_letter(col_idx)

            for cell in column:
                value = cell.value
                if value is None:
                    continue
                max_length = max(max_length, len(str(value)))

            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

        # Freeze header row
        ws.freeze_panes = "A2"

    def export_multiple_sheets(
        self,
        sheets_data: dict[str, pd.DataFrame],
        filename: str = None,
    ) -> Path:
        """
        Export multiple DataFrames to separate sheets.

        Args:
            sheets_data: Dictionary mapping sheet names to DataFrames
            filename: Custom filename (auto-generated if None)

        Returns:
            Path to created Excel file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"autoflow_multi_sheet_{timestamp}.xlsx"

        if not filename.endswith(".xlsx"):
            filename += ".xlsx"

        filepath = self.output_dir / filename

        try:
            with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
                for sheet_name, data in sheets_data.items():
                    data.to_excel(writer, sheet_name=sheet_name, index=False)

            logger.info(f"Multi-sheet Excel report saved to: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Failed to create multi-sheet Excel report: {e}")
            raise
