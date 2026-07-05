# Image for Mini AI Ops Triage: runs BOTH the FastAPI backend and the Streamlit UI
# via a tiny process supervisor (the entrypoint script below).
# Works the same on Windows, macOS and Linux.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT_API=8000 \
    PORT_UI=8501

WORKDIR /app

# System deps for psycopg and streamlit.
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps first for better layer caching.
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Application code + UI + Alembic config.
COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini ui.py ./

# Entrypoint that runs migrations, then starts API + UI together.
COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

EXPOSE 8000 8501
ENTRYPOINT ["/docker-entrypoint.sh"]
