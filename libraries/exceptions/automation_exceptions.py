"""Custom exceptions for automation errors."""
from typing import Any, Optional


class AutomationException(Exception):
    """Base exception for all automation-related errors."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        """
        Initialize automation exception.

        Args:
            message: Error message
            details: Optional dictionary with additional error details
        """
        super().__init__(message)
        self.message = message
        self.details = details or {}


class BrowserException(AutomationException):
    """Exception raised for browser-related errors."""

    pass


class SearchException(AutomationException):
    """Exception raised for search-related errors."""

    pass


class DataExtractionException(AutomationException):
    """Exception raised for data extraction errors."""

    pass


class FileServiceException(AutomationException):
    """Exception raised for file service errors."""

    pass


class ValidationException(AutomationException):
    """Exception raised for validation errors."""

    pass
