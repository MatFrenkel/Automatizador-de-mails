"""
Test fixtures - sample data files for testing.
"""

import pandas as pd
from pathlib import Path
from openpyxl import Workbook


def create_test_fixtures(fixtures_dir: Path):
    """
    Create sample test files.

    Args:
        fixtures_dir: Directory to save fixtures
    """
    fixtures_dir.mkdir(parents=True, exist_ok=True)

    # Sample CSV
    csv_data = """date,category,amount,description
2024-01-01,Sales,1000,Product A
2024-01-02,Sales,1500,Product B
2024-01-03,Refund,-100,Product A Return
2024-01-04,Sales,2000,Product C"""

    csv_file = fixtures_dir / "sample.csv"
    csv_file.write_text(csv_data, encoding="utf-8")

    # Sample Excel
    excel_file = fixtures_dir / "sample.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Transactions"

    ws.append(["date", "category", "amount", "description"])
    ws.append(["2024-01-01", "Sales", 1000, "Product A"])
    ws.append(["2024-01-02", "Sales", 1500, "Product B"])
    ws.append(["2024-01-03", "Refund", -100, "Product A Return"])
    ws.append(["2024-01-04", "Sales", 2000, "Product C"])

    wb.save(excel_file)

    print(f"Test fixtures created in: {fixtures_dir}")


if __name__ == "__main__":
    # Create fixtures when run directly
    fixtures_dir = Path(__file__).parent / "fixtures"
    create_test_fixtures(fixtures_dir)
