"""Storage module for database operations and persistence."""

from .database import Database, get_database
from .models import ProcessedEmail, FileRecord, ProcessingResult

__all__ = ["Database", "get_database", "ProcessedEmail", "FileRecord", "ProcessingResult"]
