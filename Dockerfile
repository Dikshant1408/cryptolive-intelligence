# =================================================
# Base Image
# =================================================
FROM python:3.10-slim

# -------------------------------------------------
# Environment
# -------------------------------------------------
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_HOME=/app

WORKDIR $APP_HOME

# -------------------------------------------------
# System Dependencies (minimal)
# -------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# -------------------------------------------------
# Python Dependencies (cached layer)
# -------------------------------------------------
COPY requirements.txt .

RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# -------------------------------------------------
# Application Code
# -------------------------------------------------
COPY src/ ./src/
COPY config/ ./config/

# ❌ DO NOT COPY .env INTO IMAGE
# Runtime env must be injected via docker-compose / k8s

# -------------------------------------------------
# Runtime Directories
# -------------------------------------------------
RUN mkdir -p cache persistence logs demo_data && \
    adduser --disabled-password --gecos "" appuser && \
    chown -R appuser:appuser $APP_HOME

# -------------------------------------------------
# Security: Run as non-root
# -------------------------------------------------
USER appuser

# -------------------------------------------------
# Network
# -------------------------------------------------
EXPOSE 8000

# -------------------------------------------------
# Entrypoint
# -------------------------------------------------
CMD ["python", "-m", "src.main"]
