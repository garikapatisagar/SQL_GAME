import datetime as dt
import logging
from decimal import Decimal
from typing import Any, Dict, List, Tuple

import psycopg2
import psycopg2.extras
import sqlparse
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlparse.tokens import Keyword

from .config import get_settings
from .db import close_pool, get_connection, init_pool
from .game import (
    CASE_BRIEF,
    LEVELS,
    SCHEMA_SUMMARY,
    create_session,
    evaluate_levels,
    get_session,
    level_to_payload,
    next_locked_level,
    record_query,
)

logger = logging.getLogger("shadow-query")
logging.basicConfig(level=logging.INFO)

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Interactive SQL mystery: Shadow Query — The Data Conspiracy",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    session_id: str = Field(..., alias="sessionId")
    query: str

    class Config:
        allow_population_by_field_name = True


class ValidateRequest(BaseModel):
    session_id: str = Field(..., alias="sessionId")
    query: str

    class Config:
        allow_population_by_field_name = True


class HintRequest(BaseModel):
    session_id: str = Field(..., alias="sessionId")
    level: int | None = None

    class Config:
        allow_population_by_field_name = True


DISALLOWED_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "GRANT",
    "REVOKE",
    "TRUNCATE",
    "VACUUM",
    "COPY",
    "CALL",
    "DO",
}

DISALLOWED_PHRASES = {("FOR", "UPDATE"), ("SELECT", "INTO")}


@app.on_event("startup")
def on_startup() -> None:
    init_pool()


@app.on_event("shutdown")
def on_shutdown() -> None:
    close_pool()


@app.get("/api/start")
def start_case() -> Dict[str, Any]:
    state = create_session()
    logger.info("New investigation session %s started", state.session_id)
    return {
        "sessionId": state.session_id,
        "caseBrief": CASE_BRIEF,
        "schema": SCHEMA_SUMMARY,
        "levelOverview": [
            {
                "id": level.id,
                "title": level.title,
                "objective": level.objective,
            }
            for level in LEVELS
        ],
        "unlocked": [],
        "message": "Session initialized. Run SELECT intelligence to unlock clues.",
    }


@app.post("/api/query")
def run_query(payload: QueryRequest) -> Dict[str, Any]:
    state = get_session(payload.session_id)
    query = payload.query.strip()
    validate_select_query(query)

    try:
        rows, truncated = execute_readonly_query(query)
        record_query(state, query, len(rows))
    except psycopg2.Error as exc:
        logger.warning("Query failed: %s", exc)
        record_query(state, query, 0, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query execution failed. Ensure the statement is valid SQL and references existing tables.",
        )

    unlocked = evaluate_levels(state, rows)

    return {
        "rows": rows,
        "rowCount": len(rows),
        "truncated": truncated,
        "unlocked": unlocked,
        "progress": sorted(state.unlocked_levels),
        "nextObjective": next_locked_level(state),
    }


@app.post("/api/validate")
def validate_final(payload: ValidateRequest) -> Dict[str, Any]:
    state = get_session(payload.session_id)
    if LEVELS[-1].id not in state.unlocked_levels:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Level 5 clue not unlocked yet. Keep probing the data before submitting the indictment.",
        )

    query = payload.query.strip()
    validate_select_query(query)

    try:
        rows, _ = execute_readonly_query(query)
        record_query(state, query, len(rows))
    except psycopg2.Error as exc:
        record_query(state, query, 0, error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Validation query failed to execute. Refine the statement and try again.",
        )

    if not rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Validation requires at least one row summarising the suspect evidence.",
        )

    if not final_result_matches(rows[0]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Evidence incomplete. Ensure the result exposes suspect_id, event_ts, and method tying together the sabotage.",
        )

    return {
        "message": "Case closed. Shadow Query confirms the saboteur and method. Archive the findings.",
        "result": rows[0],
    }


@app.post("/api/hints")
def fetch_hint(payload: HintRequest) -> Dict[str, Any]:
    state = get_session(payload.session_id)

    if payload.level is not None:
        level = next((lvl for lvl in LEVELS if lvl.id == payload.level), None)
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
                "unlocked": level.id in state.unlocked_levels,
            }
        }

    upcoming = next_locked_level(state)
    if not upcoming:
        return {
            "hint": {
                "message": "All levels unlocked. Compose the final indictment and submit via /api/validate.",
            }
        }

    return {"hint": upcoming}


def validate_select_query(query: str) -> None:
    if not query:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Empty query submitted."
        )

    parsed = sqlparse.parse(query)
    if len(parsed) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only a single SELECT statement is permitted.",
        )

    statement = parsed[0]
    if statement.get_type() != "SELECT":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only read-only SELECT statements are permitted.",
        )

    keywords = [token for token in statement.flatten() if token.ttype in Keyword]
    for token in keywords:
        value = token.value.upper()
        if value in DISALLOWED_KEYWORDS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Keyword '{value}' is not allowed.",
            )

    for current, nxt in zip(keywords, keywords[1:]):
        pair = (current.value.upper(), nxt.value.upper())
        if pair in DISALLOWED_PHRASES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Pattern '{pair[0]} {pair[1]}' is not permitted in challenge mode.",
            )


def execute_readonly_query(query: str) -> Tuple[List[Dict[str, Any]], bool]:
    with get_connection() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
            cursor.execute(query)
            fetch_size = settings.query_row_limit + 1
            rows = cursor.fetchmany(fetch_size)
    truncated = False
    if len(rows) == fetch_size:
        rows = rows[: settings.query_row_limit]
        truncated = True
    serialized = [serialize_row(dict(row)) for row in rows]
    return serialized, truncated


def serialize_row(row: Dict[str, Any]) -> Dict[str, Any]:
    serialized: Dict[str, Any] = {}
    for key, value in row.items():
        serialized[key] = serialize_value(value)
    return serialized


def serialize_value(value: Any) -> Any:
    if isinstance(value, dt.datetime):
        return value.isoformat()
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, dt.time):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    return value


def final_result_matches(row: Dict[str, Any]) -> bool:
    lowered = {k.lower(): v for k, v in row.items()}
    suspect = lowered.get("suspect_id") or lowered.get("suspect")
    if suspect != "EMP005":
        return False

    event_ts = lowered.get("event_ts") or lowered.get("timestamp")
    event_dt: dt.datetime | None
    if isinstance(event_ts, str):
        try:
            event_dt = dt.datetime.fromisoformat(event_ts.replace("Z", "+00:00"))
        except ValueError:
            event_dt = None
    elif isinstance(event_ts, dt.datetime):
        event_dt = event_ts
    else:
        event_dt = None

    if not event_dt:
        return False

    target_date = dt.date(2024, 4, 22)
    if event_dt.date() != target_date or event_dt.hour != 2:
        return False

    method_value = lowered.get("method") or ""
    if not isinstance(method_value, str):
        return False

    method_lower = method_value.lower()
    required_terms = ["checksum", "shadow", "payroll"]
    hits = [term for term in required_terms if term in method_lower]
    if len(hits) < 2:
        return False

    return True


@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    logger.debug("%s %s -> %s", request.method, request.url.path, response.status_code)
    return response
