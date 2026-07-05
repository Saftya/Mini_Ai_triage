#!/bin/sh
# Start Mini AI Ops Triage inside the container:
#   1. apply Alembic migrations
#   2. launch FastAPI (uvicorn)  in the background
#   3. launch Streamlit UI       in the foreground
# Both log to stdout so `docker logs` shows everything.
set -e

echo "==> Running Alembic migrations..."
alembic upgrade head

echo "==> Starting FastAPI backend on :${PORT_API}..."
uvicorn app.main:app --host 0.0.0.0 --port "${PORT_API}" &

echo "==> Starting Streamlit UI on :${PORT_UI}..."
streamlit run ui.py \
    --server.address 0.0.0.0 \
    --server.port "${PORT_UI}" \
    --server.headless true \
    --browser.gatherUsageStats false
