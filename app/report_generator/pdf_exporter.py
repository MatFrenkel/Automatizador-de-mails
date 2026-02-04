"""
PDF report exporter.

Generates PDF reports with tables and formatting.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import logging

logger = logging.getLogger(__name__)


class PDFExporter:
    """Exports data to PDF reports."""

    def __init__(self, output_dir: Path):
        """
        Initialize PDF exporter.

        Args:
            output_dir: Directory to save PDF files
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()

        # Create custom styles
        self.title_style = ParagraphStyle(
            "CustomTitle",
            parent=self.styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1f4788"),
            spaceAfter=30,
            alignment=TA_CENTER,
        )

        self.heading_style = ParagraphStyle(
            "CustomHeading",
            parent=self.styles["Heading2"],
            fontSize=14,
            textColor=colors.HexColor("#2e5c8a"),
            spaceAfter=12,
            alignment=TA_LEFT,
        )

    def export(
        self,
        data: pd.DataFrame,
        summary_data: pd.DataFrame = None,
        filename: str = None,
        report_title: str = "AutoFlow Report",
        max_rows: int = 100,
    ) -> Path:
        """
        Export data to PDF.

        Args:
            data: Main data DataFrame
            summary_data: Optional summary DataFrame
            filename: Custom filename (auto-generated if None)
            report_title: Title for the report
            max_rows: Maximum rows to include in detailed data (to prevent huge PDFs)

        Returns:
            Path to created PDF file
        """
        # Generate filename if not provided
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"autoflow_report_{timestamp}.pdf"

        if not filename.endswith(".pdf"):
            filename += ".pdf"

        filepath = self.output_dir / filename

        try:
            # Create PDF document
            doc = SimpleDocTemplate(
                str(filepath),
                pagesize=landscape(letter),
                rightMargin=0.35 * inch,
                leftMargin=0.35 * inch,
                topMargin=0.35 * inch,
                bottomMargin=0.35 * inch,
            )

            # Build content
            story = []

            # Title
            story.append(Paragraph(report_title, self.title_style))

            # Metadata
            metadata_text = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Paragraph(metadata_text, self.styles["Normal"]))
            story.append(Spacer(1, 20))

            # Summary section
            if summary_data is not None and not summary_data.empty:
                story.append(Paragraph("Summary", self.heading_style))
                summary_table = self._create_table(summary_data, max_rows=50)
                story.append(summary_table)
                story.append(Spacer(1, 20))

            # Detailed data section
            if not data.empty:
                story.append(Paragraph("Detailed Data", self.heading_style))

                # Limit rows for PDF
                if len(data) > max_rows:
                    logger.warning(f"Limiting detailed data to {max_rows} rows (total: {len(data)})")
                    data_to_show = data.head(max_rows)
                    story.append(
                        Paragraph(
                            f"<i>Showing first {max_rows} of {len(data)} total records</i>",
                            self.styles["Normal"],
                        )
                    )
                    story.append(Spacer(1, 10))
                else:
                    data_to_show = data

                data_table = self._create_table(data_to_show)
                story.append(data_table)

            # Build PDF
            doc.build(story)
            logger.info(f"PDF report saved to: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Failed to create PDF report: {e}")
            raise

    def _create_table(self, df: pd.DataFrame, max_rows: int = None) -> Table:
        """
        Create a formatted ReportLab table from DataFrame.

        Args:
            df: DataFrame to convert
            max_rows: Maximum number of rows to include

        Returns:
            ReportLab Table object
        """
        # Limit rows if specified
        if max_rows and len(df) > max_rows:
            df = df.head(max_rows)

        # Convert DataFrame to list of lists
        data = [df.columns.tolist()] + df.values.tolist()

        # Truncate long strings to prevent overflow
        for i, row in enumerate(data):
            data[i] = [str(cell)[:50] + "..." if len(str(cell)) > 50 else str(cell) for cell in row]

        # Create table
        table = Table(data)

        # Apply styling
        style = TableStyle([
            # Header row
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 12),

            # Data rows
            ("BACKGROUND", (0, 1), (-1, -1), colors.white),
            ("TEXTCOLOR", (0, 1), (-1, -1), colors.black),
            ("ALIGN", (0, 1), (-1, -1), "LEFT"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 8),
            ("TOPPADDING", (0, 1), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 6),

            # Borders
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

            # Alternating row colors
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
        ])

        table.setStyle(style)
        return table

    def export_summary_only(
        self,
        summary_data: pd.DataFrame,
        filename: str = None,
        report_title: str = "AutoFlow Summary Report",
    ) -> Path:
        """
        Export summary-only PDF report.

        Args:
            summary_data: Summary DataFrame
            filename: Custom filename (auto-generated if None)
            report_title: Title for the report

        Returns:
            Path to created PDF file
        """
        return self.export(
            data=pd.DataFrame(),  # Empty data
            summary_data=summary_data,
            filename=filename,
            report_title=report_title,
        )
