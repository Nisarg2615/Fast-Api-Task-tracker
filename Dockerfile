# ─────────────────────────────────────────────
# Stage 1 — builder
#   Installs all dependencies into a virtual env.
#   Nothing from this stage is copied to the final
#   image except the venv itself, so build tools
#   (gcc, pip cache, etc.) stay out of production.
# ─────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build dependencies (needed to compile some packages)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create an isolated virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements first — this layer is cached as long as
# requirements.txt doesn't change, making rebuilds fast.
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


# ─────────────────────────────────────────────
# Stage 2 — production image (backend)
#   Slim base + only the venv from stage 1.
#   No compiler, no pip, no build cache.
# ─────────────────────────────────────────────
FROM python:3.11-slim AS backend

WORKDIR /app

# Pull in the pre-built virtual environment only
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application source
COPY backend/   ./backend/
COPY .env.example .env

# Persistent volume mount point for the SQLite database file.
# docker run -v task_data:/app/data  (or docker-compose volumes)
RUN mkdir -p /app/data
ENV DATABASE_URL="sqlite+aiosqlite:///./data/tasks.db"

# Non-root user for security
RUN useradd --no-create-home --shell /bin/false appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# uvicorn reads the app from the backend package.
# --host 0.0.0.0 is required inside Docker (127.0.0.1 is not reachable from outside the container).
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]


# ─────────────────────────────────────────────
# Stage 3 — frontend (Streamlit)
#   Separate stage so you can deploy each service
#   independently if needed.
# ─────────────────────────────────────────────
FROM python:3.11-slim AS frontend

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY frontend/  ./frontend/
COPY .env.example .env

# When running with docker-compose, API_BASE_URL must point to
# the backend *service name* (not 127.0.0.1).
# Override with:  docker run -e API_BASE_URL=http://backend:8000 ...
ENV API_BASE_URL="http://backend:8000"

RUN useradd --no-create-home --shell /bin/false appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8501

CMD ["streamlit", "run", "frontend/app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
