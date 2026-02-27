"""Logging configuration for Shadow Query application."""

import logging
import sys
from typing import Any, Dict


def setup_logging(level: str = "INFO") -> None:
    """
    Configure application-wide logging.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


class RequestLogger:
    """Utility class for structured request logging."""

    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def log_request(
        self,
        method: str,
        path: str,
        status_code: int,
        extra: Dict[str, Any] | None = None,
    ) -> None:
        """
        Log HTTP request details.

        Args:
            method: HTTP method
            path: Request path
            status_code: Response status code
            extra: Additional context to log
        """
        message = f"{method} {path} -> {status_code}"
        if extra:
            message += f" | {extra}"
        self.logger.info(message)

    def log_query_execution(
        self,
        session_id: str,
        query: str,
        row_count: int,
        execution_time_ms: float | None = None,
        error: str | None = None,
    ) -> None:
        """
        Log SQL query execution details.

        Args:
            session_id: Session identifier
            query: SQL query (truncated for logging)
            row_count: Number of rows returned
            execution_time_ms: Query execution time in milliseconds
            error: Error message if query failed
        """
        query_preview = query[:100] + "..." if len(query) > 100 else query
        if error:
            self.logger.warning(
                f"Query failed | session={session_id} | error={error} | query={query_preview}"
            )
        else:
            execution_info = f"time={execution_time_ms}ms" if execution_time_ms else ""
            self.logger.info(
                f"Query executed | session={session_id} | rows={row_count} | {execution_info} | query={query_preview}"
            )
