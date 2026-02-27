"""Domain models for Shadow Query application."""

import datetime as dt
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set


@dataclass
class Level:
    """Represents a game level with objectives, clues, and validation logic."""

    id: int
    title: str
    objective: str
    clue: str
    hint: str
    validator: Optional[Callable[[List[Dict[str, Any]]], bool]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert level to dictionary representation."""
        return {
            "id": self.id,
            "title": self.title,
            "objective": self.objective,
            "clue": self.clue,
            "hint": self.hint,
        }

    def to_overview_dict(self) -> Dict[str, Any]:
        """Convert level to overview dictionary (without clue and hint)."""
        return {
            "id": self.id,
            "title": self.title,
            "objective": self.objective,
        }


@dataclass
class SessionState:
    """Represents a user's investigation session state."""

    session_id: str
    created_at: dt.datetime
    unlocked_levels: Set[int] = field(default_factory=set)
    query_log: List[Dict[str, Any]] = field(default_factory=list)

    def is_level_unlocked(self, level_id: int) -> bool:
        """Check if a level is unlocked."""
        return level_id in self.unlocked_levels

    def unlock_level(self, level_id: int) -> None:
        """Unlock a level."""
        self.unlocked_levels.add(level_id)

    def add_query_log(
        self,
        query: str,
        rowcount: int,
        error: Optional[str] = None,
    ) -> None:
        """Add a query to the query log."""
        self.query_log.append(
            {
                "ran_at": dt.datetime.utcnow().isoformat(),
                "query": query,
                "rowcount": rowcount,
                "error": error,
            }
        )
