# ── Build stage ──────────────────────────────────────────────────────────────
FROM python:3.12-slim AS base

# Keep Python output unbuffered (important for container logs)
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install system dependencies for httpx[socks] (requires libssl)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (layer cache)
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy source
COPY . .

# Create logs directory
RUN mkdir -p logs

# Run as non-root for security
RUN useradd --create-home botuser
RUN chown -R botuser:botuser /app
USER botuser

CMD ["python", "main.py"]
