"""Extension 1: Redis Cache.

Goal: cache identical incident messages so repeated /triage calls are fast
and don't re-hit the LLM.

Contract to implement:
    get_cached(message) -> dict | None
    set_cached(message, result: dict) -> None

Integration points:
    - app/triage.py: call get_cached() at the top of run_triage(),
      and set_cached() after computing a result.
    - app/schemas.py: add `cached: bool = False` to TriageResponse and set it True
      when the result came from cache.
    - .env: set REDIS_CACHE_ENABLED=true and REDIS_URL=redis://localhost:6379/0
      (use docker compose up -d redis for a local Redis).

Hints:
    import redis, json
    r = redis.from_url(settings.REDIS_URL)
    key = f"triage:{hashlib.sha256(message.encode()).hexdigest()}"
"""
import hashlib
import json
import redis

from app.config import settings


def _key(message: str) -> str:
    digest = hashlib.sha256(message.encode("utf-8")).hexdigest()
    return f"triage:{digest}"


def get_cached(message: str):
    """Return cached triage dict for the message, or None."""
    if not settings.REDIS_CACHE_ENABLED:
        return None
    try:
        r = redis.from_url(settings.REDIS_URL, decode_responses=True)
        raw = r.get(_key(message))
        return json.loads(raw) if raw else None
    except Exception:  # Redis недоступен -> ведём себя как cache miss
        return None


def set_cached(message: str, result: dict) -> None:
    """Store triage result for the message (TTL 5 min)."""
    if not settings.REDIS_CACHE_ENABLED:
        return
    try:
        r = redis.from_url(settings.REDIS_URL, decode_responses=True)
        r.setex(_key(message), 300, json.dumps(result))
    except Exception:  # запись в кэш не должна ронять триаж
        pass