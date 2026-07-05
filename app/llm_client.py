"""OpenAI-compatible client for the Alem Plus / Gemma4 model.

TASK: implement / verify the LLM call so POST /triage returns source="llm".

The skeleton below already works, but you should:
  1. Put your ALEMPLUS_API_KEY in .env and set LLM_ENABLED=true.
  2. (Optional) Tune the prompt for your routing/severity rules.
  3. (Optional, Extension 2: Langfuse) wrap this call with tracing.
"""
import json
import logging

from openai import OpenAI

from .config import settings
from .schemas import TriageResult

logger = logging.getLogger(__name__)

# TODO(student): keep this prompt aligned with the fields in TriageResult.
SYSTEM_PROMPT = """You are an AI Ops incident triage assistant.

Analyze the incident and return ONLY valid JSON.

Fields:
- service: one of ["PostgreSQL", "Redis", "MinIO", "GitLab", "API", "Unknown"]
- category: one of ["database", "cache", "storage", "ci_cd", "backend", "unknown"]
- severity: one of ["low", "medium", "high", "critical"]
- probable_cause: short explanation
- recommended_action: short action
- route: one of ["backend_team", "infra_team", "devops_team", "support_team", "on_call"]

Return ONLY the JSON object, without markdown fences or extra text.
"""

USER_PROMPT_TEMPLATE = """Incident:
{message}"""


def _build_client() -> OpenAI:
    return OpenAI(
        api_key=settings.ALEMPLUS_API_KEY,
        base_url=settings.ALEMPLUS_BASE_URL,
        timeout=settings.LLM_TIMEOUT_SECONDS,
    )


def _parse_llm_json(content: str) -> TriageResult | None:
    """Best-effort parse of the model response into a TriageResult."""
    if not content:
        return None
    text = content.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        logger.warning("LLM returned invalid JSON: %r", content[:200])
        return None
    try:
        result = TriageResult(**data)
    except Exception as exc:  # noqa: BLE001
        logger.warning("LLM JSON did not match schema: %s", exc)
        return None
    result.source = "llm"
    return result


def classify_with_llm(message: str) -> tuple[TriageResult | None, str | None]:
    """Call the LLM and return (result, raw_response).

    On any failure (no key, network error, invalid JSON) returns (None, raw_or_None)
    so the caller can fall back to rules.
    """
    # TODO(student): make sure LLM_ENABLED and the API key are set in .env.
    if not settings.ALEMPLUS_API_KEY:
        logger.info("ALEMPLUS_API_KEY not set; skipping LLM")
        return None, None
    if not settings.ALEMPLUS_BASE_URL or not settings.ALEMPLUS_MODEL:
        logger.info("ALEMPLUS_BASE_URL or ALEMPLUS_MODEL not set; skipping LLM")
        return None, None

    client = _build_client()
    try:
        # TODO(student, Extension 2: Langfuse): trace this call
        # (prompt, model, latency, response, error, source).
        resp = client.chat.completions.create(
            model=settings.ALEMPLUS_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": USER_PROMPT_TEMPLATE.format(message=message)},
            ],
            temperature=0,
        )
    except Exception as exc:  # noqa: BLE001
        logger.warning("LLM request failed: %s", exc)
        return None, None

    raw = resp.choices[0].message.content if resp.choices else None
    return _parse_llm_json(raw), raw
