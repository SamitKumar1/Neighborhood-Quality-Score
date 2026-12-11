#!/usr/bin/env bash
set -euo pipefail

# Backup PostgreSQL/PostGIS database to a timestamped custom-format dump.
# Uses the running PostGIS 16 Docker container if present, or local pg_dump.
# Usage: ./scripts/backup_db.sh [output_dir]

BACKUP_DIR="${1:-./backups}"
mkdir -p "$BACKUP_DIR"

DB_NAME="${POSTGRES_DB:-neighbourhood_score}"
DB_USER="${POSTGRES_USER:-samit}"
DB_HOST="${POSTGRES_HOST:-localhost}"
DB_PORT="${POSTGRES_PORT:-5432}"
PG_CONTAINER="${PG_CONTAINER:-neighborhood-quality-score-db-1}"

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT_FILE="${BACKUP_DIR}/${DB_NAME}_${STAMP}.dump"

echo "Creating backup of ${DB_NAME} -> ${OUT_FILE}"
if command -v docker >/dev/null 2>&1 && docker ps --format '{{.Names}}' | grep -qx "$PG_CONTAINER"; then
  docker exec -e PGPASSWORD="${PGPASSWORD:-}" "$PG_CONTAINER" \
    pg_dump -U "$DB_USER" -Fc "$DB_NAME" > "$OUT_FILE"
else
  pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -Fc -f "$OUT_FILE" "$DB_NAME"
fi
echo "Backup complete: ${OUT_FILE} ($(du -h "$OUT_FILE" | cut -f1))"
