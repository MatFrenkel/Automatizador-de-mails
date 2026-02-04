"""
Email processor for filtering emails and handling attachments.

Parses email messages and downloads attachments.
"""

import email
from email.header import decode_header
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import logging

from .imap_client import IMAPClient
from email.message import Message
logger = logging.getLogger(__name__)


class EmailProcessor:
    """Processes emails and extracts attachments."""

    def __init__(self, imap_client: IMAPClient, download_path: Path):
        """
        Initialize email processor.

        Args:
            imap_client: Connected IMAP client
            download_path: Directory to save attachments
        """
        self.imap_client = imap_client
        self.download_path = download_path
        self.download_path.mkdir(parents=True, exist_ok=True)

    def get_unprocessed_emails(
        self,
        sender_filter: str = "",
        subject_filter: str = "",
        days_back: int = 7,
        unread_only: bool = True,
    ) -> list[dict]:
        """
        Get unprocessed emails matching filters.

        Args:
            sender_filter: Filter by sender email (empty = all)
            subject_filter: Filter by subject keywords (empty = all)
            days_back: Number of days to look back
            unread_only: Only fetch unread emails

        Returns:
            List of email dictionaries with metadata
        """
        # Build search criteria
        criteria_parts = []

        if unread_only:
            criteria_parts.append("UNSEEN")

        # Date filter
        since_date = (datetime.now() - timedelta(days=days_back)).strftime("%d-%b-%Y")
        criteria_parts.append(f'SINCE "{since_date}"')

        # Sender filter
        if sender_filter:
            criteria_parts.append(f'FROM "{sender_filter}"')

        # Subject filter
        if subject_filter:
            criteria_parts.append(f'SUBJECT "{subject_filter}"')

        criteria = " ".join(criteria_parts) if criteria_parts else "ALL"

        # Select inbox
        self.imap_client.select_mailbox("INBOX")

        # Search for emails
        email_ids = self.imap_client.search(criteria)

        if not email_ids:
            logger.info("No emails found matching criteria")
            return []

        # Process each email
        emails = []
        for email_id in email_ids:
            try:
                email_data = self._parse_email(email_id)
                if email_data:
                    emails.append(email_data)
            except Exception as e:
                logger.error(f"Failed to parse email {email_id}: {e}")
                continue

        logger.info(f"Retrieved {len(emails)} emails")
        return emails

    def _parse_email(self, email_id: str) -> Optional[dict]:
        """
        Parse email and extract metadata.

        Args:
            email_id: Email ID to parse

        Returns:
            Dictionary with email data or None if parsing fails
        """
        try:
            # Fetch email
            status, data = self.imap_client.fetch(email_id, "(RFC822)")

            if status != "OK" or not data or data[0] is None:
                logger.warning(f"Failed to fetch email {email_id}")
                return None

            # Parse email message
            email_body = data[0][1]
            msg = email.message_from_bytes(email_body)

            # Extract metadata
            sender = self._decode_header(msg.get("From", ""))
            subject = self._decode_header(msg.get("Subject", ""))
            date_str = msg.get("Date", "")
            message_id = msg.get("Message-ID", email_id)

            # Parse date
            try:
                email_date = email.utils.parsedate_to_datetime(date_str)
                received_date = email_date.isoformat()
            except:
                received_date = datetime.now().isoformat()

            # Count and extract attachments
            attachments = self._extract_attachments(msg, email_id)

            email_data = {
                "email_id": message_id,
                "imap_id": email_id,
                "sender": sender,
                "subject": subject,
                "received_date": received_date,
                "attachment_count": len(attachments),
                "attachments": attachments,
            }

            logger.debug(f"Parsed email: {subject} from {sender}")
            return email_data

        except Exception as e:
            logger.error(f"Error parsing email {email_id}: {e}")
            return None

    def _extract_attachments(self, msg: email.message.Message, email_id: str) -> list[dict]:
        """
        Extract and save attachments from email.

        Args:
            msg: Email message object
            email_id: Email ID (for organizing downloads)

        Returns:
            List of attachment dictionaries
        """
        attachments = []

        for part in msg.walk():
            # Check if part is an attachment
            if part.get_content_maintype() == "multipart":
                continue

            if part.get("Content-Disposition") is None:
                continue

            filename = part.get_filename()
            if not filename:
                continue

            # Decode filename
            filename = self._decode_header(filename)

            # Determine file type
            file_extension = Path(filename).suffix.lower()
            supported_extensions = [".csv", ".xlsx", ".xls", ".pdf"]

            if file_extension not in supported_extensions:
                logger.debug(f"Skipping unsupported attachment: {filename}")
                continue

            # Save attachment
            try:
                filepath = self._save_attachment(part, filename, email_id)
                
                attachment_data = {
                    "filename": filename,
                    "file_type": file_extension[1:],  # Remove leading dot
                    "download_path": str(filepath),
                    "file_size": filepath.stat().st_size if filepath.exists() else 0,
                }
                
                attachments.append(attachment_data)
                logger.info(f"Downloaded attachment: {filename}")

            except Exception as e:
                logger.error(f"Failed to save attachment {filename}: {e}")
                continue

        return attachments

    def _save_attachment(self, part: email.message.Message, filename: str, email_id: str) -> Path:
        """
        Save attachment to disk.

        Args:
            part: Email part containing attachment
            filename: Filename to save as
            email_id: Email ID for organizing files

        Returns:
            Path to saved file
        """
        # Create subdirectory for this email's attachments
        email_dir = self.download_path / f"email_{email_id[:30]}"  # Truncate for safety
        email_dir.mkdir(parents=True, exist_ok=True)

        # Save file
        filepath = email_dir / filename
        
        # Handle duplicate filenames
        counter = 1
        original_filepath = filepath
        while filepath.exists():
            stem = original_filepath.stem
            suffix = original_filepath.suffix
            filepath = email_dir / f"{stem}_{counter}{suffix}"
            counter += 1

        # Write file
        with open(filepath, "wb") as f:
            f.write(part.get_payload(decode=True))

        return filepath

    def _decode_header(self, header: str) -> str:
        """
        Decode email header (handles encoding).

        Args:
            header: Header string to decode

        Returns:
            Decoded string
        """
        if not header:
            return ""

        decoded_parts = []
        for part, encoding in decode_header(header):
            if isinstance(part, bytes):
                decoded_parts.append(part.decode(encoding or "utf-8", errors="ignore"))
            else:
                decoded_parts.append(str(part))

        return "".join(decoded_parts)

    def mark_email_processed(self, email_id: str):
        """
        Mark an email as processed (seen).

        Args:
            email_id: IMAP email ID to mark
        """
        try:
            self.imap_client.mark_as_seen(email_id)
            logger.info(f"Marked email {email_id} as processed")
        except Exception as e:
            logger.error(f"Failed to mark email {email_id} as processed: {e}")
