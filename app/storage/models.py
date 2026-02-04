"""
Data models for AutoFlow Reports.

Provides CRUD operations for database entities.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import logging

from .database import Database

logger = logging.getLogger(__name__)


@dataclass
class ProcessedEmail:
    """Represents a processed email record."""

    email_id: str
    sender: str
    subject: str
    received_date: str
    processed_date: str
    attachment_count: int = 0
    id: Optional[int] = None

    @classmethod
    def create(cls, db: Database, email_data: dict) -> "ProcessedEmail":
        """
        Create a new processed email record.

        Args:
            db: Database instance
            email_data: Dictionary with email information

        Returns:
            ProcessedEmail instance with assigned ID
        """
        query = """
        INSERT INTO processed_emails 
        (email_id, sender, subject, received_date, processed_date, attachment_count)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            email_data["email_id"],
            email_data["sender"],
            email_data.get("subject", ""),
            email_data["received_date"],
            email_data.get("processed_date", datetime.now().isoformat()),
            email_data.get("attachment_count", 0),
        )

        try:
            email_id = db.execute_update(query, params)
            logger.info(f"Created processed email record: {email_data['email_id']}")
            return cls(id=email_id, **email_data)
        except Exception as e:
            logger.error(f"Failed to create processed email: {e}")
            raise

    @classmethod
    def get_by_email_id(cls, db: Database, email_id: str) -> Optional["ProcessedEmail"]:
        """
        Get processed email by email_id.

        Args:
            db: Database instance
            email_id: Email ID to search for

        Returns:
            ProcessedEmail instance or None if not found
        """
        query = "SELECT * FROM processed_emails WHERE email_id = ?"
        results = db.execute_query(query, (email_id,))

        if results:
            row = results[0]
            return cls(
                id=row["id"],
                email_id=row["email_id"],
                sender=row["sender"],
                subject=row["subject"],
                received_date=row["received_date"],
                processed_date=row["processed_date"],
                attachment_count=row["attachment_count"],
            )
        return None

    @classmethod
    def exists(cls, db: Database, email_id: str) -> bool:
        """
        Check if email has been processed.

        Args:
            db: Database instance
            email_id: Email ID to check

        Returns:
            True if email exists, False otherwise
        """
        return cls.get_by_email_id(db, email_id) is not None


@dataclass
class FileRecord:
    """Represents a file record."""

    email_id: int
    filename: str
    file_type: str
    download_path: str
    processed_date: str
    file_size: Optional[int] = None
    id: Optional[int] = None

    @classmethod
    def create(cls, db: Database, file_data: dict) -> "FileRecord":
        """
        Create a new file record.

        Args:
            db: Database instance
            file_data: Dictionary with file information

        Returns:
            FileRecord instance with assigned ID
        """
        query = """
        INSERT INTO file_records 
        (email_id, filename, file_type, file_size, download_path, processed_date)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            file_data["email_id"],
            file_data["filename"],
            file_data["file_type"],
            file_data.get("file_size"),
            file_data["download_path"],
            file_data.get("processed_date", datetime.now().isoformat()),
        )

        try:
            file_id = db.execute_update(query, params)
            logger.info(f"Created file record: {file_data['filename']}")
            return cls(id=file_id, **file_data)
        except Exception as e:
            logger.error(f"Failed to create file record: {e}")
            raise

    @classmethod
    def get_by_email_id(cls, db: Database, email_id: int) -> list["FileRecord"]:
        """
        Get all file records for an email.

        Args:
            db: Database instance
            email_id: Email database ID

        Returns:
            List of FileRecord instances
        """
        query = "SELECT * FROM file_records WHERE email_id = ?"
        results = db.execute_query(query, (email_id,))

        return [
            cls(
                id=row["id"],
                email_id=row["email_id"],
                filename=row["filename"],
                file_type=row["file_type"],
                file_size=row["file_size"],
                download_path=row["download_path"],
                processed_date=row["processed_date"],
            )
            for row in results
        ]


@dataclass
class ProcessingResult:
    """Represents a file processing result."""

    file_id: int
    status: str
    processed_date: str
    record_count: int = 0
    error_message: Optional[str] = None
    id: Optional[int] = None

    @classmethod
    def create(cls, db: Database, result_data: dict) -> "ProcessingResult":
        """
        Create a new processing result.

        Args:
            db: Database instance
            result_data: Dictionary with processing result information

        Returns:
            ProcessingResult instance with assigned ID
        """
        query = """
        INSERT INTO processing_results 
        (file_id, record_count, status, error_message, processed_date)
        VALUES (?, ?, ?, ?, ?)
        """
        params = (
            result_data["file_id"],
            result_data.get("record_count", 0),
            result_data["status"],
            result_data.get("error_message"),
            result_data.get("processed_date", datetime.now().isoformat()),
        )

        try:
            result_id = db.execute_update(query, params)
            logger.info(f"Created processing result for file_id={result_data['file_id']}, status={result_data['status']}")
            return cls(id=result_id, **result_data)
        except Exception as e:
            logger.error(f"Failed to create processing result: {e}")
            raise

    @classmethod
    def get_by_file_id(cls, db: Database, file_id: int) -> Optional["ProcessingResult"]:
        """
        Get processing result by file_id.

        Args:
            db: Database instance
            file_id: File database ID

        Returns:
            ProcessingResult instance or None if not found
        """
        query = "SELECT * FROM processing_results WHERE file_id = ? ORDER BY created_at DESC LIMIT 1"
        results = db.execute_query(query, (file_id,))

        if results:
            row = results[0]
            return cls(
                id=row["id"],
                file_id=row["file_id"],
                record_count=row["record_count"],
                status=row["status"],
                error_message=row["error_message"],
                processed_date=row["processed_date"],
            )
        return None

    @classmethod
    def get_failed(cls, db: Database) -> list["ProcessingResult"]:
        """
        Get all failed processing results.

        Args:
            db: Database instance

        Returns:
            List of ProcessingResult instances with status='failed'
        """
        query = "SELECT * FROM processing_results WHERE status = 'failed' ORDER BY created_at DESC"
        results = db.execute_query(query)

        return [
            cls(
                id=row["id"],
                file_id=row["file_id"],
                record_count=row["record_count"],
                status=row["status"],
                error_message=row["error_message"],
                processed_date=row["processed_date"],
            )
            for row in results
        ]
