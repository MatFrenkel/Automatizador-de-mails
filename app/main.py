"""
AutoFlow Reports - Main Application

Orchestrates the complete email processing workflow.
"""

import sys
from pathlib import Path
from datetime import datetime
import logging

from app.config import get_settings, setup_logger
from app.storage import get_database, ProcessedEmail, FileRecord, ProcessingResult
from app.email_reader import IMAPClient, EmailProcessor
from app.file_processor import (
    CSVProcessor,
    ExcelProcessor,
    PDFProcessor,
    DataNormalizer,
    ProcessingError,
)

from app.report_generator import ReportBuilder, ExcelExporter, PDFExporter

# Initialize logger
logger = None


def initialize_application():
    """Initialize application components."""
    global logger

    # Load settings
    settings = get_settings()

    # Setup logging
    log_file = settings.logs_path / "autoflow.log"
    logger = setup_logger(
        name="autoflow",
        log_file=log_file,
        log_level=settings.log_level,
        max_bytes=settings.log_max_size_mb * 1024 * 1024,
        backup_count=settings.log_backup_count,
    )

    logger.info("=" * 80)
    logger.info("AutoFlow Reports - Starting")
    logger.info("=" * 80)

    # Initialize database
    db = get_database(settings.database_path)
    logger.info(f"Database initialized: {settings.database_path}")

    return settings, db


def process_emails(settings, db):
    """
    Process emails and download attachments.

    Args:
        settings: Application settings
        db: Database instance

    Returns:
        List of email data dictionaries with attachments
    """
    logger.info("Connecting to email server...")

    try:
        # Connect to IMAP server
        with IMAPClient(
            host=settings.email_host,
            port=settings.email_port,
            user=settings.email_user,
            password=settings.email_password,
        ) as imap_client:

            # Process emails
            email_processor = EmailProcessor(imap_client, settings.download_path)

            # Get unprocessed emails
            emails = email_processor.get_unprocessed_emails(
                sender_filter=settings.email_sender_filter,
                subject_filter=settings.email_subject_filter,
                days_back=settings.email_days_back,
                unread_only=settings.email_unread_only,
            )

            if not emails:
                logger.info("No new emails to process")
                return []

            # Filter out already processed emails
            new_emails = []
            for email_data in emails:
                if not ProcessedEmail.exists(db, email_data["email_id"]):
                    new_emails.append(email_data)
                else:
                    logger.debug(f"Email already processed: {email_data['email_id']}")

            logger.info(f"Found {len(new_emails)} new emails to process")

            # Save email records to database
            for email_data in new_emails:
                email_record = ProcessedEmail.create(
                    db,
                    {
                        "email_id": email_data["email_id"],
                        "sender": email_data["sender"],
                        "subject": email_data["subject"],
                        "received_date": email_data["received_date"],
                        "processed_date": datetime.now().isoformat(),
                        "attachment_count": email_data["attachment_count"],
                    },
                )

                # Save file records
                for attachment in email_data["attachments"]:
                    FileRecord.create(
                        db,
                        {
                            "email_id": email_record.id,
                            "filename": attachment["filename"],
                            "file_type": attachment["file_type"],
                            "file_size": attachment["file_size"],
                            "download_path": attachment["download_path"],
                            "processed_date": datetime.now().isoformat(),
                        },
                    )

                # Mark email as processed
                email_processor.mark_email_processed(email_data["imap_id"])

            return new_emails

    except Exception as e:
        logger.error(f"Email processing failed: {e}", exc_info=True)
        return []


def process_files(emails, db, settings):
    """
    Process downloaded files and normalize data.

    Args:
        emails: List of email data dictionaries
        db: Database instance
        settings: Application settings

    Returns:
        List of DataFrames with processed data
    """
    all_data = []

    for email_data in emails:
        for attachment in email_data["attachments"]:
            filepath = Path(attachment["download_path"])
            file_type = attachment["file_type"]

            logger.info(f"Processing file: {filepath.name} ({file_type})")

            try:
                # Select appropriate processor
                if file_type == "csv":
                    processor = CSVProcessor(filepath, settings.expected_columns)
                elif file_type in ["xlsx", "xls"]:
                    processor = ExcelProcessor(filepath, settings.expected_columns)
                elif file_type == "pdf":
                    processor = PDFProcessor(filepath, settings.expected_columns)
                else:
                    logger.warning(f"Unsupported file type: {file_type}")
                    continue

                # Process file
                df = processor.process()

                # Normalize data
                df = DataNormalizer.auto_normalize(df)

                # Add metadata columns
                df["source_file"] = filepath.name
                df["processed_date"] = datetime.now().isoformat()

                all_data.append(df)

                # Save processing result
                # Find file record
                file_records = FileRecord.get_by_email_id(db, email_data.get("db_id", 0))
                for file_record in file_records:
                    if file_record.filename == attachment["filename"]:
                        ProcessingResult.create(
                            db,
                            {
                                "file_id": file_record.id,
                                "record_count": len(df),
                                "status": "success",
                                "processed_date": datetime.now().isoformat(),
                            },
                        )
                        break

                logger.info(f"Successfully processed {filepath.name}: {len(df)} records")

            except ProcessingError as e:
                logger.error(f"Failed to process {filepath.name}: {e}")

                # Save error result
                file_records = FileRecord.get_by_email_id(db, email_data.get("db_id", 0))
                for file_record in file_records:
                    if file_record.filename == attachment["filename"]:
                        ProcessingResult.create(
                            db,
                            {
                                "file_id": file_record.id,
                                "record_count": 0,
                                "status": "failed",
                                "error_message": str(e),
                                "processed_date": datetime.now().isoformat(),
                            },
                        )
                        break

            except Exception as e:
                logger.error(f"Unexpected error processing {filepath.name}: {e}", exc_info=True)

    return all_data


def generate_reports(all_data, settings):
    """
    Generate Excel and PDF reports.

    Args:
        all_data: List of DataFrames with processed data
        settings: Application settings
    """
    if not all_data:
        logger.warning("No data to generate reports")
        return

    # Combine all data
    import pandas as pd
    combined_data = pd.concat(all_data, ignore_index=True)

    logger.info(f"Generating reports from {len(combined_data)} total records")

    # Build reports
    report_builder = ReportBuilder(combined_data)
    summary_df = report_builder.create_summary_report()

    # Generate Excel report
    try:
        excel_exporter = ExcelExporter(settings.reports_path)
        excel_file = excel_exporter.export(
            data=combined_data,
            summary_data=summary_df,
            report_title=f"AutoFlow Report - {datetime.now().strftime('%Y-%m-%d')}",
        )
        logger.info(f"Excel report generated: {excel_file}")
    except Exception as e:
        logger.error(f"Failed to generate Excel report: {e}", exc_info=True)

    # Generate PDF report
    try:
        pdf_exporter = PDFExporter(settings.reports_path)
        pdf_file = pdf_exporter.export(
            data=combined_data,
            summary_data=summary_df,
            report_title=f"AutoFlow Report - {datetime.now().strftime('%Y-%m-%d')}",
            max_rows=100,  # Limit PDF size
        )
        logger.info(f"PDF report generated: {pdf_file}")
    except Exception as e:
        logger.error(f"Failed to generate PDF report: {e}", exc_info=True)


def main():
    """Main application entry point."""
    exit_code = 0

    try:
        # Initialize
        settings, db = initialize_application()

        # Process emails and download attachments
        emails = process_emails(settings, db)

        if not emails:
            logger.info("No emails to process. Exiting.")
            return 0

        # Process files
        all_data = process_files(emails, db, settings)

        # Generate reports
        generate_reports(all_data, settings)

        logger.info("=" * 80)
        logger.info("AutoFlow Reports - Completed Successfully")
        logger.info("=" * 80)

    except KeyboardInterrupt:
        logger.warning("Process interrupted by user")
        exit_code = 130

    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        exit_code = 1

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
