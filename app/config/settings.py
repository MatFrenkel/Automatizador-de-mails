"""
Configuration management for AutoFlow Reports.

Loads and validates settings from environment variables.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing."""
    pass


class Settings:
    """Application settings loaded from environment variables."""

    def __init__(self):
        """Initialize settings from environment variables."""
        # Load .env file if it exists
        load_dotenv()

        # Email configuration
        self.email_host = self._get_required("EMAIL_HOST")
        self.email_port = int(self._get_env("EMAIL_PORT", "993"))
        self.email_user = self._get_required("EMAIL_USER")
        self.email_password = self._get_required("EMAIL_PASSWORD")

        # Email filters
        self.email_sender_filter = self._get_env("EMAIL_SENDER_FILTER", "")
        self.email_subject_filter = self._get_env("EMAIL_SUBJECT_FILTER", "")
        self.email_days_back = int(self._get_env("EMAIL_DAYS_BACK", "7"))
        self.email_unread_only = self._get_env("EMAIL_UNREAD_ONLY", "true").lower() == "true"

        # File paths
        self.download_path = Path(self._get_env("DOWNLOAD_PATH", "./downloads"))
        self.reports_path = Path(self._get_env("REPORTS_PATH", "./reports"))
        self.logs_path = Path(self._get_env("LOGS_PATH", "./logs"))
        self.database_path = Path(self._get_env("DATABASE_PATH", "./autoflow.db"))

        # Logging configuration
        self.log_level = self._get_env("LOG_LEVEL", "INFO").upper()
        self.log_max_size_mb = int(self._get_env("LOG_MAX_SIZE_MB", "10"))
        self.log_backup_count = int(self._get_env("LOG_BACKUP_COUNT", "5"))

        # Processing configuration
        self.expected_columns = self._parse_list(self._get_env("EXPECTED_COLUMNS", ""))
        self.date_format = self._get_env("DATE_FORMAT", "%Y-%m-%d")

        # Report configuration
        self.report_frequency = self._get_env("REPORT_FREQUENCY", "daily")
        self.report_include_details = self._get_env("REPORT_INCLUDE_DETAILS", "true").lower() == "true"

        # Ensure directories exist
        self._create_directories()

    def _get_env(self, key: str, default: str = "") -> str:
        """Get environment variable with default value."""
        return os.getenv(key, default)

    def _get_required(self, key: str) -> str:
        """Get required environment variable, raise error if missing."""
        value = os.getenv(key)
        if not value:
            raise ConfigurationError(
                f"Required configuration '{key}' not found. "
                f"Please set it in your .env file or environment."
            )
        return value

    def _parse_list(self, value: str) -> list[str]:
        """Parse comma-separated string into list."""
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]

    def _create_directories(self):
        """Create required directories if they don't exist."""
        for path in [self.download_path, self.reports_path, self.logs_path]:
            path.mkdir(parents=True, exist_ok=True)

    def validate(self):
        """Validate configuration values."""
        # Validate log level
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_log_levels:
            raise ConfigurationError(
                f"Invalid LOG_LEVEL '{self.log_level}'. "
                f"Must be one of: {', '.join(valid_log_levels)}"
            )

        # Validate email port
        if not (1 <= self.email_port <= 65535):
            raise ConfigurationError(f"Invalid EMAIL_PORT '{self.email_port}'. Must be between 1 and 65535.")

        # Validate report frequency
        valid_frequencies = ["daily", "weekly", "monthly"]
        if self.report_frequency not in valid_frequencies:
            raise ConfigurationError(
                f"Invalid REPORT_FREQUENCY '{self.report_frequency}'. "
                f"Must be one of: {', '.join(valid_frequencies)}"
            )

        # Validate days back
        if self.email_days_back < 1:
            raise ConfigurationError(f"EMAIL_DAYS_BACK must be at least 1, got {self.email_days_back}")

    def __repr__(self) -> str:
        """String representation (hides password)."""
        return (
            f"Settings("
            f"email_host={self.email_host}, "
            f"email_port={self.email_port}, "
            f"email_user={self.email_user}, "
            f"database_path={self.database_path})"
        )


# Singleton instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
        _settings.validate()
    return _settings
