"""Rule-based and hard fallback classification.

TASK: improve routing/severity rules so the service classifies incidents
well even without the LLM.

The skeleton below works for a few keywords. Extend RULES and CAUSE_ACTIONS
to cover more real-world incident wordings you expect during the demo.
"""
import re

from .schemas import TriageResult

# Keyword -> (service, category, route)
# TODO(student): add more patterns (e.g. CPU, memory, disk, network, auth).
RULES = [
    (re.compile(r"postgres|pgsql|slow query|database", re.I),
     "PostgreSQL", "database", "backend_team"),
    (re.compile(r"redis|cache|memcache", re.I),
     "Redis", "cache", "backend_team"),
    (re.compile(r"minio|s3|bucket|upload|object storage", re.I),
     "MinIO", "storage", "infra_team"),
    (re.compile(r"gitlab|pipeline|runner|ci/?cd|deploy", re.I),
     "GitLab", "ci_cd", "devops_team"),
    (re.compile(r"\bapi\b|backend|500|502|503|timeout|latency", re.I),
     "API", "backend", "on_call"),
]

# Hints that bump severity up.
CRITICAL_HINTS = re.compile(r"production|outage|down|critical|data loss", re.I)
HIGH_HINTS = re.compile(r"500|timeout|unavailable|overloaded|slow", re.I)

CAUSE_ACTIONS = {
    "database": (
        "Slow queries or connection pool exhaustion",
        "Check slow queries, indexes and active connections",
    ),
    "cache": (
        "Cache is unavailable or overloaded",
        "Check cache health, memory usage and connection limits",
    ),
    "storage": (
        "Object storage issue (quota, connectivity or permissions)",
        "Check bucket health, disk space and network access",
    ),
    "ci_cd": (
        "CI/CD pipeline or runner failure",
        "Check pipeline logs, runner status and deployment history",
    ),
    "backend": (
        "Application/backend error after deploy or under load",
        "Check application logs, error rate and recent deployments",
    ),
}


def _severity_for(message: str) -> str:
    if CRITICAL_HINTS.search(message):
        return "critical"
    if HIGH_HINTS.search(message):
        return "high"
    return "medium"


def classify_with_rules(message: str) -> TriageResult:
    """Return a TriageResult derived from keyword rules."""
    for pattern, service, category, route in RULES:
        if pattern.search(message):
            cause, action = CAUSE_ACTIONS[category]
            return TriageResult(
                service=service,
                category=category,
                severity=_severity_for(message),
                probable_cause=cause,
                recommended_action=action,
                route=route,
                source="rules",
            )
    return fallback_response()


def fallback_response() -> TriageResult:
    """Last-resort result used when neither LLM nor rules can classify."""
    return TriageResult(
        service="Unknown",
        category="unknown",
        severity="medium",
        probable_cause="LLM unavailable or invalid response",
        recommended_action="Send to human review",
        route="support_team",
        source="fallback",
    )
