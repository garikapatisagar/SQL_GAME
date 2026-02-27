"""Query execution and validation API routes."""

from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from app.core.exceptions import (
    InvalidQueryException,
    LevelNotUnlockedException,
    QueryExecutionException,
    SessionNotFoundException,
)
from app.core.logging_config import get_logger
from app.models.requests import QueryRequest, ValidateRequest
from app.services.game_service import GameService
from app.services.query_service import QueryService
from app.services.session_service import SessionService

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["query"])

# Initialize services
game_service = GameService()
query_service = QueryService()
session_service = SessionService()


@router.post("/query")
def run_query(payload: QueryRequest) -> Dict[str, Any]:
    """
    Execute a SQL query and evaluate level progression.

    Args:
        payload: Query request containing session ID and SQL query

    Returns:
        Query results, unlocked levels, and progression status

    Raises:
        HTTPException: If session not found, query invalid, or execution fails
    """
    # Get session
    try:
        state = session_service.get_session(payload.session_id)
    except SessionNotFoundException as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )

    query = payload.query.strip()

    # Execute query
    try:
        rows, truncated = query_service.execute_query(query)
        session_service.record_query(state, query, len(rows))
    except InvalidQueryException as exc:
        session_service.record_query(state, query, 0, error=exc.message)
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )
    except QueryExecutionException as exc:
        session_service.record_query(state, query, 0, error=exc.message)
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )

    # Evaluate levels
    unlocked = game_service.evaluate_levels(state, rows)

    return {
        "rows": rows,
        "rowCount": len(rows),
        "truncated": truncated,
        "unlocked": unlocked,
        "progress": sorted(state.unlocked_levels),
        "nextObjective": game_service.get_next_locked_level(state),
    }


@router.post("/validate")
def validate_final(payload: ValidateRequest) -> Dict[str, Any]:
    """
    Validate the final indictment query.

    Args:
        payload: Validation request containing session ID and final query

    Returns:
        Validation result with confirmation message

    Raises:
        HTTPException: If validation fails or prerequisites not met
    """
    # Get session
    try:
        state = session_service.get_session(payload.session_id)
    except SessionNotFoundException as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )

    # Check Level 5 is unlocked
    try:
        game_service.check_level_5_unlocked(state)
    except LevelNotUnlockedException as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )

    query = payload.query.strip()

    # Execute validation query
    try:
        rows, _ = query_service.execute_query(query)
        session_service.record_query(state, query, len(rows))
    except (InvalidQueryException, QueryExecutionException) as exc:
        session_service.record_query(state, query, 0, error=exc.message)
        raise HTTPException(
            status_code=exc.status_code,
            detail="Validation query failed to execute. Refine the statement and try again.",
        )

    # Validate result
    if not rows:
        raise HTTPException(
            status_code=400,
            detail="Validation requires at least one row summarising the suspect evidence.",
        )

    if not game_service.validate_final_result(rows[0]):
        raise HTTPException(
            status_code=400,
            detail="Evidence incomplete. Ensure the result exposes suspect_id, event_ts, and method tying together the sabotage.",
        )

    return {
        "message": "Case closed. Shadow Query confirms the saboteur and method. Archive the findings.",
        "result": rows[0],
    }
