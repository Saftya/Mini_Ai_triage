"""Pydantic schemas for request/response validation."""
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class TriageRequest(BaseModel):
    """Incoming incident description."""

    message: str = Field(..., min_length=1, description="Raw incident text")


class TriageResult(BaseModel):
    """The classification produced by the LLM, rules or fallback."""

    model_config = ConfigDict(extra="ignore")

    service: str
    category: str
    severity: str
    probable_cause: str
    recommended_action: str
    route: str
    source: str = "rules"


class TriageResponse(TriageResult):
    """Full response returned by POST /triage, including persistence info."""

    id: int
    message: str
    raw_llm_response: str | None = None
    saved: bool = True
    created_at: datetime | None = None

    # TODO(student, Extension 1: Redis Cache): add `"cached": bool`.
    cached: bool = False

    # TODO(student, Extension 4: Score API): add score + score_reason.
    score: float | None = None
    score_reason: str | None = None

    # TODO(student, Extension 9: Human Review Queue):
    # needs_human_review: bool = False
