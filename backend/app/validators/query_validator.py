"""SQL query validation logic."""

from typing import List

import sqlparse
from sqlparse.tokens import Keyword

from app.core.exceptions import InvalidQueryException
from app.models.constants import DISALLOWED_KEYWORDS, DISALLOWED_PHRASES


class QueryValidator:
    """Validates SQL queries to ensure they are safe and read-only."""

    def __init__(self) -> None:
        self.disallowed_keywords = DISALLOWED_KEYWORDS
        self.disallowed_phrases = DISALLOWED_PHRASES

    def validate(self, query: str) -> None:
        """
        Validate a SQL query.

        Args:
            query: The SQL query to validate

        Raises:
            InvalidQueryException: If the query is invalid or unsafe
        """
        if not query or not query.strip():
            raise InvalidQueryException("Empty query submitted.")

        self._validate_single_statement(query)
        self._validate_select_only(query)
        self._validate_keywords(query)
        self._validate_phrases(query)

    def _validate_single_statement(self, query: str) -> None:
        """
        Validate that only a single statement is provided.

        Args:
            query: The SQL query to validate

        Raises:
            InvalidQueryException: If multiple statements are provided
        """
        parsed = sqlparse.parse(query)
        if len(parsed) != 1:
            raise InvalidQueryException("Only a single SELECT statement is permitted.")

    def _validate_select_only(self, query: str) -> None:
        """
        Validate that the query is a SELECT statement.

        Args:
            query: The SQL query to validate

        Raises:
            InvalidQueryException: If the query is not a SELECT statement
        """
        parsed = sqlparse.parse(query)
        statement = parsed[0]
        if statement.get_type() != "SELECT":
            raise InvalidQueryException(
                "Only read-only SELECT statements are permitted."
            )

    def _validate_keywords(self, query: str) -> None:
        """
        Validate that no disallowed keywords are present.

        Args:
            query: The SQL query to validate

        Raises:
            InvalidQueryException: If disallowed keywords are found
        """
        parsed = sqlparse.parse(query)
        statement = parsed[0]
        keywords = self._extract_keywords(statement)

        for token in keywords:
            value = token.value.upper()
            if value in self.disallowed_keywords:
                raise InvalidQueryException(f"Keyword '{value}' is not allowed.")

    def _validate_phrases(self, query: str) -> None:
        """
        Validate that no disallowed phrase patterns are present.

        Args:
            query: The SQL query to validate

        Raises:
            InvalidQueryException: If disallowed phrases are found
        """
        parsed = sqlparse.parse(query)
        statement = parsed[0]
        keywords = self._extract_keywords(statement)

        for current, nxt in zip(keywords, keywords[1:]):
            pair = (current.value.upper(), nxt.value.upper())
            if pair in self.disallowed_phrases:
                raise InvalidQueryException(
                    f"Pattern '{pair[0]} {pair[1]}' is not permitted in challenge mode."
                )

    def _extract_keywords(self, statement) -> List:
        """
        Extract all keyword tokens from a SQL statement.

        Args:
            statement: Parsed SQL statement

        Returns:
            List of keyword tokens
        """
        return [token for token in statement.flatten() if token.ttype in Keyword]
