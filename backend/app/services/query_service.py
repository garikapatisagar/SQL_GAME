"""Query execution service."""

from typing import Any, Dict, List, Tuple

import psycopg2
import psycopg2.extras

from app.core.config import get_settings
from app.core.exceptions import QueryExecutionException
from app.core.logging_config import get_logger
from app.db import get_connection
from app.utils.serializers import DataSerializer
from app.validators.query_validator import QueryValidator

logger = get_logger(__name__)
settings = get_settings()


class QueryService:
    """Service for executing and managing SQL queries."""

    def __init__(self) -> None:
        self.validator = QueryValidator()
        self.serializer = DataSerializer()

    def execute_query(self, query: str) -> Tuple[List[Dict[str, Any]], bool]:
        """
        Execute a validated SQL query.

        Args:
            query: SQL query to execute

        Returns:
            Tuple of (serialized rows, truncated flag)

        Raises:
            InvalidQueryException: If query validation fails
            QueryExecutionException: If query execution fails
        """
        # Validate query first
        self.validator.validate(query)

        # Execute query
        try:
            rows, truncated = self._execute_readonly_query(query)
            return rows, truncated
        except psycopg2.Error as exc:
            logger.warning(f"Query failed: {exc}")
            raise QueryExecutionException(
                message="Query execution failed. Ensure the statement is valid SQL and references existing tables.",
                original_error=exc,
            )

    def _execute_readonly_query(
        self, query: str
    ) -> Tuple[List[Dict[str, Any]], bool]:
        """
        Execute a read-only SQL query against the database.

        Args:
            query: SQL query to execute

        Returns:
            Tuple of (serialized rows, truncated flag)
        """
        with get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query)
                fetch_size = settings.query_row_limit + 1
                rows = cursor.fetchmany(fetch_size)

        # Check if results were truncated
        truncated = False
        if len(rows) == fetch_size:
            rows = rows[: settings.query_row_limit]
            truncated = True

        # Serialize rows
        serialized = self.serializer.serialize_rows([dict(row) for row in rows])
        return serialized, truncated
