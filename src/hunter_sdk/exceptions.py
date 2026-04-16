"""Custom exceptions for the SDK."""


class HunterSdkError(RuntimeError):
    """Base exception for all SDK errors."""


class ConfigError(HunterSdkError):
    """Raised when SDK configuration is invalid."""


class HunterApiError(HunterSdkError):
    """Raised when Hunter API returns an error response."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        """Create an API error instance."""
        super().__init__(message)
        self.status_code = status_code
