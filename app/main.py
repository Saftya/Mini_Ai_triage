"""FastAPI application: Mini AI Ops / Support Triage (student version).

This runs out of the box (rule-based fallback). As you complete the TODOs,
enable the corresponding extensions: Redis cache, /metrics, /review-queue,
/triage-from-image, /triage-from-audio.
"""
import logging

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from extensions.score_api import score_result

from .config import settings
from .crud import create_incident, get_incident, list_incidents
from .db import get_db
from .schemas import TriageRequest, TriageResponse, TriageResult
from .triage import run_triage

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Mini AI Ops Triage (student)",
    description="Classify technical incidents with Alem Plus / Gemma4 and rule-based fallback.",
    version="1.0.0",
)

# The Streamlit UI calls the API from the browser (JS fetch), so allow CORS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    """Liveness probe — always 200 if the process is up."""
    return {"status": "ok", "service": "mini-ai-ops-triage"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)) -> dict:
    """Readiness probe — checks DB connectivity and reports LLM mode."""
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail=f"DB not ready: {exc}")
    return {
        "status": "ready",
        "database_url": settings.DATABASE_URL,
        "llm_enabled": settings.LLM_ENABLED,
        "llm_configured": bool(settings.ALEMPLUS_API_KEY and settings.ALEMPLUS_MODEL),
        "model": settings.ALEMPLUS_MODEL,
    }


@app.post("/triage", response_model=TriageResponse)
def triage(payload: TriageRequest, db: Session = Depends(get_db)) -> TriageResponse:
    """Classify an incident, persist it and return the structured result."""
    result, raw, cached = run_triage(payload.message)
    score, score_reason = score_result(payload.message, result)

    incident = create_incident(
        db,
        message=payload.message,
        service=result.service,
        category=result.category,
        severity=result.severity,
        probable_cause=result.probable_cause,
        recommended_action=result.recommended_action,
        route=result.route,
        source=result.source,
        raw_llm_response=raw,
    )

    return TriageResponse(
        id=incident.id,
        message=incident.message,
        service=incident.service,
        category=incident.category,
        severity=incident.severity,
        probable_cause=incident.probable_cause,
        recommended_action=incident.recommended_action,
        route=incident.route,
        source=incident.source,
        raw_llm_response=incident.raw_llm_response,
        saved=True,
        created_at=incident.created_at,
        cached=cached,
        score=score,
        score_reason=score_reason,
    )


@app.get("/incidents")
def incidents(db: Session = Depends(get_db)) -> list[TriageResponse]:
    rows = list_incidents(db)
    return [TriageResponse(
        id=r.id, message=r.message, service=r.service, category=r.category,
        severity=r.severity, probable_cause=r.probable_cause,
        recommended_action=r.recommended_action, route=r.route, source=r.source,
        raw_llm_response=r.raw_llm_response, saved=True, created_at=r.created_at,
    ) for r in rows]


@app.get("/incidents/{incident_id}", response_model=TriageResponse)
def incident(incident_id: int, db: Session = Depends(get_db)) -> TriageResponse:
    row = get_incident(db, incident_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return TriageResponse(
        id=row.id, message=row.message, service=row.service, category=row.category,
        severity=row.severity, probable_cause=row.probable_cause,
        recommended_action=row.recommended_action, route=row.route, source=row.source,
        raw_llm_response=row.raw_llm_response, saved=True, created_at=row.created_at,
    )


# ----------------------------------------------------------------------------
# Extension endpoints (uncomment / implement as you go)
# ----------------------------------------------------------------------------

# TODO(student, Extension 8: /metrics Endpoint):
# @app.get("/metrics")
# def metrics(db: Session = Depends(get_db)) -> dict:
#     from .crud import metrics as compute_metrics
#     return compute_metrics(db)

# TODO(student, Extension 9: Human Review Queue):
# @app.get("/review-queue")
# def review_queue(db: Session = Depends(get_db)) -> list[TriageResponse]:
#     from .crud import review_queue as rows
#     ...

# TODO(student, Extension 5: Deepseek OCR Incident Creator):
# @app.post("/triage-from-image")
# def triage_from_image(file: UploadFile, db: Session = Depends(get_db)) -> TriageResponse:
#     from ..extensions.ocr_tool import extract_text_from_image
#     text = extract_text_from_image(file)
#     ...  # call run_triage(text) -> save -> return

# TODO(student, Extension 6: Speech-to-text Ticket Creator):
# @app.post("/triage-from-audio")
# def triage_from_audio(file: UploadFile, db: Session = Depends(get_db)) -> TriageResponse:
#     from ..extensions.speech_to_text_tool import transcribe_audio
#     text = transcribe_audio(file)
#     ...  # call run_triage(text) -> save -> return
