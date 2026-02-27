"""Custom exceptions for Shadow Query application."""

from typing import Any, Dict, Optional


class ShadowQueryException(Exception):
    """Base exception for all Shadow Query exceptions."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class SessionNotFoundException(ShadowQueryException):
    """Raised when a session is not found."""

    def __init__(self, session_id: str) -> None:
        super().__init__(
            message=f"Session '{session_id}' not found. Restart the case from /api/start.",
            status_code=404,
            details={"session_id": session_id},
        )


class InvalidQueryException(ShadowQueryException):
    """Raised when a query is invalid."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(
            message=message,
            status_code=400,
            details=details or {},
        )


class QueryExecutionException(ShadowQueryException):
    """Raised when query execution fails."""

    def __init__(self, message: str, original_error: Optional[Exception] = None) -> None:
        details = {"original_error": str(original_error)} if original_error else {}
        super().__init__(
            message=message,
            status_code=400,
            details=details,
        )


class ValidationException(ShadowQueryException):
    """Raised when validation fails."""

    def __init__(self, message: str) -> None:
        super().__init__(
            message=message,
            status_code=400,
        )


class LevelNotUnlockedException(ShadowQueryException):
    """Raised when trying to access a level that hasn't been unlocked."""

    def __init__(self, level_id: int) -> None:
        super().__init__(
            message=f"Level {level_id} clue not unlocked yet. Keep probing the data.",
            status_code=400,
            details={"level_id": level_id},
        )
