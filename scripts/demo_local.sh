#!/usr/bin/env bash
set -euo pipefail

# Reproducible Local Demonstration Startup Check
# Starts PostgreSQL/PostGIS, applies migrations, verifies data quality,
# and prints backend/frontend startup commands.

echo "1. Starting PostgreSQL/PostGIS via docker-compose.yml..."
docker compose up -d db

echo "2. Applying Alembic migrations..."
(cd backend && ./venv/bin/alembic upgrade head)

echo "3. Running pre-publication data-quality check..."
(cd backend && ./venv/bin/python -m app.ops_cli check-quality)

echo ""
echo "Local database is ready and verified (zero 99acres/internal data exposed via public APIs)."
echo "Start Backend:  cd backend && ./venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000"
echo "Start Frontend: cd frontend && npm run dev"
echo "Open App:       http://localhost:5173"
