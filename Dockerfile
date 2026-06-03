# syntax=docker/dockerfile:1
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System deps for psycopg2 / Pillow / scikit-learn build wheels.
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

# Ensure the entrypoint is executable with LF endings.
RUN sed -i 's/\r$//' /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Build-time settings. Inlined per-RUN so they NEVER persist into the runtime
# image (real values come from the environment / .env at container start).
# A throw-away DB_HOST satisfies the config guard; no DB connection is made.
ARG BUILD_ENV="DEBUG=False SECRET_KEY=build-time-only-not-used-at-runtime-xxxxxxxxxx ALLOWED_HOSTS=build.local DB_HOST=127.0.0.1 DB_NAME=b DB_USER=b DB_PASSWORD=b"

# 1) Compile static assets with the hashed manifest storage (needs DEBUG=False).
RUN env $BUILD_ENV python manage.py collectstatic --noinput

# 2) Train the AI models so the image ships ready — the ML path is always live,
#    never the keyword baseline. (Live tickets are folded in again at startup.)
RUN env $BUILD_ENV python manage.py train_ai

# Non-root user for security.
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["gunicorn", "incidentops_project.wsgi:application", \
     "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", \
     "--access-logfile", "-", "--error-logfile", "-"]
