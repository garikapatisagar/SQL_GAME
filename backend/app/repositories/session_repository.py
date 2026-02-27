"""Session repository for managing session storage."""

import datetime as dt
import threading
import uuid
from typing import Dict, Optional

from app.core.exceptions import SessionNotFoundException
from app.models.domain import SessionState


class SessionRepository:
    """
    Repository for managing session state.

    This implementation uses in-memory storage with thread-safe operations.
    For production, consider using Redis or another persistent store.
    """

    def __init__(self) -> None:
        self._store: Dict[str, SessionState] = {}
        self._lock = threading.Lock()

    def create_session(self) -> SessionState:
        """
        Create a new session.

        Returns:
            Newly created SessionState
        """
        session_id = uuid.uuid4().hex
        state = SessionState(
            session_id=session_id,
            created_at=dt.datetime.utcnow(),
        )
        with self._lock:
            self._store[session_id] = state
        return state

    def get_session(self, session_id: str) -> SessionState:
        """
        Retrieve a session by ID.

        Args:
            session_id: Session identifier

        Returns:
            SessionState for the given ID

        Raises:
            SessionNotFoundException: If session doesn't exist
        """
        with self._lock:
            state = self._store.get(session_id)

        if not state:
            raise SessionNotFoundException(session_id)

        return state

    def update_session(self, state: SessionState) -> None:
        """
        Update an existing session.

        Args:
            state: Updated SessionState

        Raises:
            SessionNotFoundException: If session doesn't exist
        """
        with self._lock:
            if state.session_id not in self._store:
                raise SessionNotFoundException(state.session_id)
            self._store[state.session_id] = state

    def delete_session(self, session_id: str) -> None:
        """
        Delete a session.

        Args:
            session_id: Session identifier

        Raises:
            SessionNotFoundException: If session doesn't exist
        """
        with self._lock:
            if session_id not in self._store:
                raise SessionNotFoundException(session_id)
            del self._store[session_id]

    def session_exists(self, session_id: str) -> bool:
        """
        Check if a session exists.

        Args:
            session_id: Session identifier

        Returns:
            True if session exists, False otherwise
        """
        with self._lock:
            return session_id in self._store

    def clear_all_sessions(self) -> None:
        """Clear all sessions (useful for testing)."""
        with self._lock:
            self._store.clear()


# Singleton instance
_session_repository: Optional[SessionRepository] = None
_repository_lock = threading.Lock()


def get_session_repository() -> SessionRepository:
    """
    Get the singleton SessionRepository instance.

    Returns:
        SessionRepository instance
    """
    global _session_repository
    if _session_repository is None:
        with _repository_lock:
            if _session_repository is None:
                _session_repository = SessionRepository()
    return _session_repository
