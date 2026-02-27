"""Game-related API routes."""

from typing import Any, Dict

from fastapi import APIRouter, HTTPException, status

from app.core.exceptions import SessionNotFoundException
from app.core.logging_config import get_logger
from app.models.requests import HintRequest
from app.services.game_service import GameService
from app.services.session_service import SessionService

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["game"])

# Initialize services
game_service = GameService()
session_service = SessionService()


@router.get("/start")
def start_case() -> Dict[str, Any]:
    """
    Initialize a new investigation session.

    Returns:
        Session initialization data including case brief, schema, and levels
    """
    state = session_service.create_session()

    return {
        "sessionId": state.session_id,
        "caseBrief": game_service.case_brief,
        "schema": game_service.schema_summary,
        "levelOverview": game_service.get_level_overview(),
        "unlocked": [],
        "message": "Session initialized. Run SELECT intelligence to unlock clues.",
    }


@router.post("/hints")
def fetch_hint(payload: HintRequest) -> Dict[str, Any]:
    """
    Fetch a hint for a specific level or the next locked level.

    Args:
        payload: Hint request containing session ID and optional level ID

    Returns:
        Hint information for the requested level

    Raises:
        HTTPException: If session not found or level doesn't exist
    """
    try:
        state = session_service.get_session(payload.session_id)
    except SessionNotFoundException as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )

    # If specific level requested
    if payload.level is not None:
        level = game_service.get_level_by_id(payload.level)
        if not level:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Level {payload.level} does not exist.",
            )
        return {
            "hint": {
                "id": level.id,
                "title": level.title,
                "objective": level.objective,
                "hint": level.hint,
                "unlocked": state.is_level_unlocked(level.id),
            }
        }

    # Get next locked level
    upcoming = game_service.get_next_locked_level(state)
    if not upcoming:
        return {
            "hint": {
                "message": "All levels unlocked. Compose the final indictment and submit via /api/validate.",
            }
        }

    return {"hint": upcoming}
