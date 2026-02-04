"""
Database connection and management for AutoFlow Reports.

Provides SQLite database connection with context manager support.
"""

import sqlite3
from pathlib import Path
from typing import Optional
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class Database:
    """SQLite database manager with connection pooling."""

    def __init__(self, db_path: Path):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._connection: Optional[sqlite3.Connection] = None
        self._initialize_database()

    def _initialize_database(self):
        """Create database tables if they don't exist."""
        schema = """
        -- Processed emails table
        CREATE TABLE IF NOT EXISTS processed_emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email_id TEXT UNIQUE NOT NULL,
            sender TEXT NOT NULL,
            subject TEXT,
            received_date TEXT NOT NULL,
            processed_date TEXT NOT NULL,
            attachment_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- File records table
        CREATE TABLE IF NOT EXISTS file_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            file_type TEXT NOT NULL,
            file_size INTEGER,
            download_path TEXT NOT NULL,
            processed_date TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (email_id) REFERENCES processed_emails(id) ON DELETE CASCADE
        );

        -- Processing results table
        CREATE TABLE IF NOT EXISTS processing_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER NOT NULL,
            record_count INTEGER DEFAULT 0,
            status TEXT NOT NULL,
            error_message TEXT,
            processed_date TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (file_id) REFERENCES file_records(id) ON DELETE CASCADE
        );

        -- Create indexes for common queries
        CREATE INDEX IF NOT EXISTS idx_emails_email_id ON processed_emails(email_id);
        CREATE INDEX IF NOT EXISTS idx_emails_processed_date ON processed_emails(processed_date);
        CREATE INDEX IF NOT EXISTS idx_files_email_id ON file_records(email_id);
        CREATE INDEX IF NOT EXISTS idx_files_processed_date ON file_records(processed_date);
        CREATE INDEX IF NOT EXISTS idx_results_file_id ON processing_results(file_id);
        CREATE INDEX IF NOT EXISTS idx_results_status ON processing_results(status);
        """

        try:
            with self.get_connection() as conn:
                conn.executescript(schema)
                conn.commit()
            logger.info(f"Database initialized at {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database: {e}")
            raise

    @contextmanager
    def get_connection(self):
        """
        Get database connection as context manager.

        Yields:
            sqlite3.Connection: Database connection

        Example:
            with db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM processed_emails")
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
        finally:
            conn.close()

    def execute_query(self, query: str, params: tuple = ()) -> list:
        """
        Execute a SELECT query and return results.

        Args:
            query: SQL SELECT query
            params: Query parameters

        Returns:
            List of rows (as sqlite3.Row objects)
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()

    def execute_update(self, query: str, params: tuple = ()) -> int:
        """
        Execute an INSERT, UPDATE, or DELETE query.

        Args:
            query: SQL query
            params: Query parameters

        Returns:
            Last row ID for INSERT, or number of affected rows
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid if query.strip().upper().startswith("INSERT") else cursor.rowcount

    def execute_many(self, query: str, params_list: list[tuple]) -> int:
        """
        Execute a query multiple times with different parameters.

        Args:
            query: SQL query
            params_list: List of parameter tuples

        Returns:
            Number of affected rows
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, params_list)
            conn.commit()
            return cursor.rowcount

    def close(self):
        """Close database connection if open."""
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.debug("Database connection closed")


# Singleton instance
_database: Optional[Database] = None


def get_database(db_path: Optional[Path] = None) -> Database:
    """
    Get or create the global database instance.

    Args:
        db_path: Path to database file (required on first call)

    Returns:
        Database instance
    """
    global _database
    if _database is None:
        if db_path is None:
            raise ValueError("db_path must be provided on first call to get_database()")
        _database = Database(db_path)
    return _database
