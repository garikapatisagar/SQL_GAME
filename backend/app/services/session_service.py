"""Session management service."""

from typing import Optional

from app.core.logging_config import get_logger
from app.models.domain import SessionState
from app.repositories.session_repository import get_session_repository

logger = get_logger(__name__)


class SessionService:
    """Service for managing game sessions."""

    def __init__(self) -> None:
        self.repository = get_session_repository()

    def create_session(self) -> SessionState:
        """
        Create a new game session.

        Returns:
            Newly created SessionState
        """
        state = self.repository.create_session()
        logger.info(f"New investigation session {state.session_id} started")
        return state

    def get_session(self, session_id: str) -> SessionState:
        """
        Get an existing session.

        Args:
            session_id: Session identifier

        Returns:
            SessionState for the given ID

        Raises:
            SessionNotFoundException: If session doesn't exist
        """
        return self.repository.get_session(session_id)

    def record_query(
        self,
        state: SessionState,
        query: str,
        rowcount: int,
        error: Optional[str] = None,
    ) -> None:
        """
        Record a query execution in the session log.

        Args:
            state: Session state
            query: SQL query executed
            rowcount: Number of rows returned
            error: Error message if query failed
        """
        state.add_query_log(query, rowcount, error)
        self.repository.update_session(state)
