"""
IMAP client for connecting to email servers.

Handles authentication and connection management.
"""

import imaplib
import logging
from typing import Optional
import time

logger = logging.getLogger(__name__)


class IMAPConnectionError(Exception):
    """Raised when IMAP connection fails."""
    pass


class IMAPClient:
    """IMAP client for secure email server connections."""

    def __init__(self, host: str, port: int, user: str, password: str):
        """
        Initialize IMAP client.

        Args:
            host: IMAP server hostname
            port: IMAP server port (typically 993 for SSL)
            user: Email username
            password: Email password or app password
        """
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self._connection: Optional[imaplib.IMAP4_SSL] = None

    def connect(self, max_retries: int = 3, retry_delay: int = 5) -> imaplib.IMAP4_SSL:
        """
        Connect to IMAP server with retry logic.

        Args:
            max_retries: Maximum number of connection attempts
            retry_delay: Delay in seconds between retries

        Returns:
            IMAP4_SSL connection object

        Raises:
            IMAPConnectionError: If connection fails after all retries
        """
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Connecting to {self.host}:{self.port} (attempt {attempt}/{max_retries})")
                
                # Create SSL connection
                connection = imaplib.IMAP4_SSL(self.host, self.port)
                
                # Authenticate
                connection.login(self.user, self.password)
                
                self._connection = connection
                logger.info(f"Successfully connected as {self.user}")
                return connection

            except imaplib.IMAP4.error as e:
                logger.error(f"IMAP authentication failed: {e}")
                if attempt == max_retries:
                    raise IMAPConnectionError(f"Authentication failed: {e}")
                    
            except Exception as e:
                logger.error(f"Connection attempt {attempt} failed: {e}")
                if attempt == max_retries:
                    raise IMAPConnectionError(f"Failed to connect after {max_retries} attempts: {e}")
                    
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)

        raise IMAPConnectionError("Failed to establish connection")

    def disconnect(self):
        """Safely disconnect from IMAP server."""
        if self._connection:
            try:
                self._connection.logout()
                logger.info("Disconnected from IMAP server")
            except Exception as e:
                logger.warning(f"Error during disconnect: {e}")
            finally:
                self._connection = None

    def select_mailbox(self, mailbox: str = "INBOX") -> tuple:
        """
        Select a mailbox.

        Args:
            mailbox: Mailbox name (default: "INBOX")

        Returns:
            Tuple of (response_code, data)

        Raises:
            IMAPConnectionError: If not connected
        """
        if not self._connection:
            raise IMAPConnectionError("Not connected to IMAP server")

        try:
            response = self._connection.select(mailbox)
            logger.debug(f"Selected mailbox: {mailbox}")
            return response
        except imaplib.IMAP4.error as e:
            logger.error(f"Failed to select mailbox {mailbox}: {e}")
            raise IMAPConnectionError(f"Failed to select mailbox: {e}")

    def search(self, criteria: str) -> list[str]:
        """
        Search for emails matching criteria.

        Args:
            criteria: IMAP search criteria (e.g., "ALL", "UNSEEN", "FROM user@example.com")

        Returns:
            List of email IDs

        Raises:
            IMAPConnectionError: If not connected or search fails
        """
        if not self._connection:
            raise IMAPConnectionError("Not connected to IMAP server")

        try:
            status, data = self._connection.search(None, criteria)
            
            if status != "OK":
                logger.warning(f"Search returned status: {status}")
                return []

            # Parse email IDs
            email_ids = data[0].split()
            logger.info(f"Found {len(email_ids)} emails matching criteria: {criteria}")
            return [email_id.decode() for email_id in email_ids]

        except imaplib.IMAP4.error as e:
            logger.error(f"Search failed: {e}")
            raise IMAPConnectionError(f"Search failed: {e}")

    def fetch(self, email_id: str, parts: str = "(RFC822)") -> tuple:
        """
        Fetch email data.

        Args:
            email_id: Email ID to fetch
            parts: Parts to fetch (default: full message)

        Returns:
            Tuple of (response_code, data)

        Raises:
            IMAPConnectionError: If not connected or fetch fails
        """
        if not self._connection:
            raise IMAPConnectionError("Not connected to IMAP server")

        try:
            status, data = self._connection.fetch(email_id, parts)
            
            if status != "OK":
                logger.warning(f"Fetch returned status: {status} for email {email_id}")
                
            return status, data

        except imaplib.IMAP4.error as e:
            logger.error(f"Fetch failed for email {email_id}: {e}")
            raise IMAPConnectionError(f"Fetch failed: {e}")

    def mark_as_seen(self, email_id: str):
        """
        Mark an email as seen (read).

        Args:
            email_id: Email ID to mark

        Raises:
            IMAPConnectionError: If not connected or operation fails
        """
        if not self._connection:
            raise IMAPConnectionError("Not connected to IMAP server")

        try:
            self._connection.store(email_id, '+FLAGS', '\\Seen')
            logger.debug(f"Marked email {email_id} as seen")
        except imaplib.IMAP4.error as e:
            logger.error(f"Failed to mark email {email_id} as seen: {e}")
            raise IMAPConnectionError(f"Failed to mark as seen: {e}")

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
