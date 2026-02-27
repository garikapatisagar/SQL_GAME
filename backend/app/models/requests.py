"""Request models for Shadow Query API."""

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Request model for query execution."""

    session_id: str = Field(..., alias="sessionId")
    query: str

    class Config:
        allow_population_by_field_name = True


class ValidateRequest(BaseModel):
    """Request model for final validation."""

    session_id: str = Field(..., alias="sessionId")
    query: str

    class Config:
        allow_population_by_field_name = True


class HintRequest(BaseModel):
    """Request model for hint retrieval."""

    session_id: str = Field(..., alias="sessionId")
    level: int | None = None

    class Config:
        allow_population_by_field_name = True
