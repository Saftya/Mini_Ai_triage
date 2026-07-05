"""Streamlit UI for Mini AI Ops Triage.

Run in a SEPARATE terminal from the FastAPI backend:

    # Terminal 1 — backend
    uvicorn app.main:app --reload

    # Terminal 2 — this UI
    streamlit run ui.py

The UI talks to the FastAPI backend over HTTP (default http://localhost:8000).
Set the backend URL with -- API_URL=http://host:port  if needed.
"""
import os
import random

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000").rstrip("/")

# Sample incident texts for the "Generate" button. Covers every category the
# classifier knows about, so students can quickly exercise LLM + rules + fallback.
SAMPLE_INCIDENTS = [
    "PostgreSQL is slow, Redis timeout, API returns 500 after deploy",
    "Redis timeout during user login, cache misses spiking",
    "Users cannot upload files to the MinIO bucket, getting 403 forbidden",
    "GitLab pipeline failing on the deploy stage, runner offline",
    "API returning 502 bad gateway after the morning release",
    "PostgreSQL connection pool exhausted, too many slow queries on users table",
    "Redis memory usage at 95%, evictions increasing",
    "MinIO bucket not accessible, disk full on storage node",
    "GitLab CI runner stuck, jobs queued for 30 minutes",
    "Production outage: backend API completely down, users seeing 500 errors",
    "Latency spike on the API, p99 at 8 seconds",
    "Something weird happened with the network, not sure what",  # fallback case
]

st.set_page_config(page_title="Mini AI Ops Triage", page_icon="🛠️", layout="centered")
st.title("🛠️ Mini AI Ops Triage")
st.caption(f"backend: `{API_URL}`  ·  structured incident triage with Gemma4")


@st.cache_data(ttl=5)
def _ready() -> dict | None:
    try:
        return requests.get(f"{API_URL}/ready", timeout=3).json()
    except Exception:
        return None


@st.cache_data(ttl=5)
def _fetch_incidents() -> list[dict]:
    try:
        r = requests.get(f"{API_URL}/incidents", timeout=3)
        r.raise_for_status()
        return r.json()
    except Exception:
        return []


# --- status banner ----------------------------------------------------------
status = _ready()
if status:
    colour = "🟢" if status.get("status") == "ready" else "🟡"
    st.success(
        f"{colour} backend ready · llm_enabled={status.get('llm_enabled')} · "
        f"model={status.get('model')}"
    )
else:
    st.error("⚠️ Backend not reachable. Start it with `uvicorn app.main:app --reload`.")
    st.stop()


# --- triage form ------------------------------------------------------------
# The textarea is seeded from session_state so the "🎲 Generate" button can
# fill it with a random sample incident on every click.
if "message" not in st.session_state:
    st.session_state.message = SAMPLE_INCIDENTS[0]

_gen, _spacer = st.columns([1, 5])
with _gen:
    if st.button("🎲 Generate incident", help="Insert a random sample incident."):
        pick = random.choice(SAMPLE_INCIDENTS)
        st.session_state.message = pick

with st.form("triage", clear_on_submit=False):
    message = st.text_area(
        "Incident message",
        key="message",
        height=90,
        help="Describe the incident in free text. The LLM (or rules) will classify it.",
    )
    submitted = st.form_submit_button("🚀 Triage", use_container_width=True)

if submitted:
    if not message.strip():
        st.warning("Please enter an incident message.")
    else:
        with st.spinner("Classifying..."):
            try:
                resp = requests.post(
                    f"{API_URL}/triage",
                    json={"message": message},
                    timeout=60,
                )
                if resp.status_code != 200:
                    st.error(f"Backend error {resp.status_code}: {resp.text}")
                else:
                    data = resp.json()
                    _fetch_incidents.clear()
                    _ready.clear()
                    st.session_state["last"] = data
            except Exception as exc:  # noqa: BLE001
                st.error(f"Request failed: {exc}")


# --- last result ------------------------------------------------------------
def _severity_emoji(sev: str) -> str:
    return {
        "critical": "🔴", "high": "🟠", "medium": "🟡",
        "low": "🟢", "unknown": "⚪",
    }.get(sev, "⚪")


def _fmt_dt(value) -> str:
    """Show an ISO timestamp as a friendly local string, or '—'."""
    if not value:
        return "—"
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(value)


last = st.session_state.get("last")
if last:
    sev = last.get("severity", "")
    src = last.get("source", "")
    src_badge = {"llm": "🤖 llm", "rules": "📏 rules", "fallback": "🆘 fallback"}.get(src, src)
    st.subheader(f"{_severity_emoji(sev)} Result  ·  `{src_badge}`")

    c1, c2 = st.columns(2)
    with c1:
        st.metric("Service", last.get("service", "—"))
        st.metric("Category", last.get("category", "—"))
        st.metric("Severity", sev)
    with c2:
        st.metric("Route", last.get("route", "—"))
        st.metric("Source", src)
        st.metric("Saved", "✅" if last.get("saved") else "❌")

    st.markdown("**Probable cause:**")
    st.write(last.get("probable_cause", "—"))
    st.markdown("**Recommended action:**")
    st.write(last.get("recommended_action", "—"))

    if last.get("raw_llm_response"):
        with st.expander("Raw LLM response"):
            st.code(last["raw_llm_response"], language="json")

    st.caption(
        f"incident id: {last.get('id')}  ·  saved: {last.get('saved')}  ·  "
        f"created: {_fmt_dt(last.get('created_at'))}"
    )


# --- recent incidents -------------------------------------------------------
st.divider()
st.subheader("📋 Recent incidents")
rows = _fetch_incidents()
if not rows:
    st.caption("No incidents yet. Submit one above.")
else:
    # Parse created_at once for filtering; keep raw value too.
    from datetime import datetime, date

    def _to_date(v) -> date | None:
        if not v:
            return None
        try:
            return datetime.fromisoformat(str(v).replace("Z", "+00:00")).date()
        except Exception:
            return None

    for r in rows:
        r["_d"] = _to_date(r.get("created_at"))

    dates_present = [r["_d"] for r in rows if r["_d"]]
    min_d = min(dates_present) if dates_present else date.today()
    max_d = max(dates_present) if dates_present else date.today()

    fcol1, fcol2 = st.columns(2)
    with fcol1:
        date_from = st.date_input("From", value=min_d, min_value=min_d, max_value=max_d)
    with fcol2:
        date_to = st.date_input("To", value=max_d, min_value=min_d, max_value=max_d)

    if date_from > date_to:
        st.warning("'From' is after 'To' — showing empty table.")
        filtered = []
    else:
        filtered = [r for r in rows if r["_d"] and date_from <= r["_d"] <= date_to]

    st.caption(f"{len(filtered)} of {len(rows)} incidents")

    cols = ["id", "service", "category", "severity", "source", "route", "created_at"]
    table = [{c: r.get(c) for c in cols} for r in filtered]
    for r in table:
        r["severity"] = f"{_severity_emoji(r['severity'])} {r['severity']}"
        r["created_at"] = _fmt_dt(r.get("created_at"))
    st.table(table)

