"""Response models for Shadow Query API."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class StartSessionResponse(BaseModel):
    """Response model for session initialization."""

    session_id: str = Field(..., alias="sessionId")
    case_brief: str = Field(..., alias="caseBrief")
    schema: List[Dict[str, Any]]
    level_overview: List[Dict[str, Any]] = Field(..., alias="levelOverview")
    unlocked: List[Dict[str, Any]]
    message: str

    class Config:
        allow_population_by_field_name = True


class QueryResponse(BaseModel):
    """Response model for query execution."""

    rows: List[Dict[str, Any]]
    row_count: int = Field(..., alias="rowCount")
    truncated: bool
    unlocked: List[Dict[str, Any]]
    progress: List[int]
    next_objective: Optional[Dict[str, Any]] = Field(None, alias="nextObjective")

    class Config:
        allow_population_by_field_name = True


class ValidateResponse(BaseModel):
    """Response model for final validation."""

    message: str
    result: Dict[str, Any]


class HintResponse(BaseModel):
    """Response model for hint retrieval."""

    hint: Dict[str, Any]
