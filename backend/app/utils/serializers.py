"""Data serialization utilities."""

import datetime as dt
from decimal import Decimal
from typing import Any, Dict, List


class DataSerializer:
    """Handles serialization of database results to JSON-compatible formats."""

    @staticmethod
    def serialize_value(value: Any) -> Any:
        """
        Serialize a single value to a JSON-compatible format.

        Args:
            value: Value to serialize

        Returns:
            JSON-compatible representation of the value
        """
        if isinstance(value, dt.datetime):
            return value.isoformat()
        if isinstance(value, dt.date):
            return value.isoformat()
        if isinstance(value, dt.time):
            return value.isoformat()
        if isinstance(value, Decimal):
            return float(value)
        return value

    @staticmethod
    def serialize_row(row: Dict[str, Any]) -> Dict[str, Any]:
        """
        Serialize a database row to a JSON-compatible format.

        Args:
            row: Database row as a dictionary

        Returns:
            Serialized dictionary
        """
        return {
            key: DataSerializer.serialize_value(value) for key, value in row.items()
        }

    @staticmethod
    def serialize_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Serialize multiple database rows.

        Args:
            rows: List of database rows

        Returns:
            List of serialized dictionaries
        """
        return [DataSerializer.serialize_row(row) for row in rows]
