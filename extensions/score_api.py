"""Extension 4: Score API.

Goal: attach a quality score + reason to each triage result.

Example output to merge into TriageResponse:
    {"score": 0.82, "score_reason": "Category and route are reasonable, action is generic"}

Options:
    a) Use an AI Plus Score API endpoint (see Alem Plus docs).
    b) Ask the LLM (Gemma4) to grade the result with a second prompt.

Integration points:
    - app/main.py: after run_triage(), call score_result(message, result)
      and add the fields to the response.
    - app/schemas.py: add `score: float | None` and `score_reason: str | None`.
"""

from app.schemas import TriageResult

def score_result(message: str, result: TriageResult) -> tuple[float, str]:
    """Return (score, reason) for a triage result."""
    score = 1.0
    reasons = []

    if getattr(result, "service", None) in (None, "Unknown"):
        score -= 0.25
        reasons.append("service is Unknown")
    if getattr(result, "category", None) in (None, "unknown"):
        score -= 0.25
        reasons.append("category is unknown")

    action = (getattr(result, "recommended_action", "") or "").strip()
    if len(action) < 10:
        score -= 0.2
        reasons.append("recommended_action is too generic")

    cause = (getattr(result, "probable_cause", "") or "").strip()
    if len(cause) < 10:
        score -= 0.15
        reasons.append("probable_cause is too short")

    if getattr(result, "source", None) != "llm":
        score -= 0.1
        reasons.append("came from rule-based fallback, not LLM")

    score = max(0.0, round(score, 2))
    reason = "; ".join(reasons) if reasons else "all fields present and specific"
    return score, reason