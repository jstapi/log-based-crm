#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
/usr/local/bin/wait-for-it.sh "${POSTGRES_HOST}:${POSTGRES_PORT}" --timeout=30 --strict -- echo "PostgreSQL is up"

echo "Running Alembic migrations"
alembic upgrade head

echo "Starting application"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers