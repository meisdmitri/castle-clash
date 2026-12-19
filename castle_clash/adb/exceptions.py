"""Exceptions exposed by the project's ADB abstraction."""


class AdbClientError(RuntimeError):
    """Base error for Android Debug Bridge operations."""


class AdbConnectionError(AdbClientError):
    """Raised when an Android device cannot be reached."""


class AdbCommandError(AdbClientError):
    """Raised when an Android command or device operation fails."""
