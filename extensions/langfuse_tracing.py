"""Extension 2: Langfuse Tracing.

Goal: log each LLM / triage call to Langfuse so you can inspect prompts,
latency, responses and errors.

Fields to capture:
    prompt, model, latency_ms, response, error, source (llm/fallback/cache).

Integration points:
    - wrap the call inside app/llm_client.py:classify_with_llm()
    - .env: LANGFUSE_ENABLED=true + your Langfuse public/secret keys.

Hint:
    from langfuse import Langfuse
    lf = Langfuse()
    with lf.start_as_current_span(name="triage_llm") as span:
        span.update(input=prompt, metadata={"model": model})
        ... call the LLM ...
        span.update(output=response, status_message="ok")
"""
from app.config import settings


def trace_call(**fields) -> None:  # TODO(student): implement
    """Send a trace event to Langfuse. No-op when disabled."""
    if not settings.LANGFUSE_ENABLED:
        return
    raise NotImplementedError("Extension 2: Langfuse Tracing not implemented yet")
