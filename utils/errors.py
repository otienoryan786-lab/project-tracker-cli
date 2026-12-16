"""Custom exceptions so the CLI can show friendly messages instead of tracebacks."""


class TrackerError(Exception):
    """Base class for all application errors."""


class ValidationError(TrackerError):
    """Raised when user input is invalid (empty name, bad email, bad date...)."""


class NotFoundError(TrackerError):
    """Raised when a user, project or task cannot be found."""


class DuplicateError(TrackerError):
    """Raised when creating something that already exists."""


class StorageError(TrackerError):
    """Raised when the data file cannot be read or written."""
