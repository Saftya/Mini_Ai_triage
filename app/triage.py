"""Triage orchestration: LLM first (if enabled), then rules, then hard fallback.

TASK: wire up the caching extension here (Extension 1: Redis Cache).

Expected flow once you implement the cache:
    same message -> return cached triage result (source stays as it was)
    new message -> LLM/rules -> save to DB -> save to cache
"""
import logging

from .config import settings
from .fallback import classify_with_rules, fallback_response
from .llm_client import classify_with_llm
from .schemas import TriageResult

logger = logging.getLogger(__name__)


def run_triage(message: str) -> tuple[TriageResult, str | None]:
    """Classify an incident.

    Returns (result, raw_llm_response).
    Priority:
      1. LLM  -> if enabled, configured and returns valid JSON
      2. rules -> keyword-based classification
      3. fallback -> generic Unknown/support_team result
    """
    # TODO(student, Extension 1: Redis Cache):
    #   before computing, try to read a cached result for this message.
    #   if cache hit -> return (cached_result, None) and let the caller know.

    if settings.LLM_ENABLED:
        result, raw = classify_with_llm(message)
        if result is not None:
            # TODO(student, Extension 1: Redis Cache): write result to cache here.
            return result, raw
        logger.info("LLM did not produce a usable result; using rules")

    try:
        result = classify_with_rules(message)
        # TODO(student, Extension 1: Redis Cache): write result to cache here too.
        return result, None
    except Exception as exc:  # noqa: BLE001  pragma: no cover
        logger.exception("Rule-based classification failed: %s", exc)
        return fallback_response(), None
