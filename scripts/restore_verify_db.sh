#!/usr/bin/env bash
set -euo pipefail

# Restore a pg_dump custom-format backup into a separate verification database,
# compare key record counts against the source DB, and drop the test DB.
# Usage: ./scripts/restore_verify_db.sh <backup_file.dump>

BACKUP_FILE="${1:?Usage: $0 <backup_file.dump>}"
SRC_DB="${POSTGRES_DB:-neighbourhood_score}"
TEST_DB="${RESTORE_TEST_DB:-neighbourhood_score_restore_test}"
DB_USER="${POSTGRES_USER:-samit}"
DB_HOST="${POSTGRES_HOST:-localhost}"
DB_PORT="${POSTGRES_PORT:-5432}"
PG_CONTAINER="${PG_CONTAINER:-neighborhood-quality-score-db-1}"

USE_DOCKER=0
if command -v docker >/dev/null 2>&1 && docker ps --format '{{.Names}}' | grep -qx "$PG_CONTAINER"; then
  USE_DOCKER=1
fi

run_psql() {
  local db="$1"
  local sql="$2"
  if [ "$USE_DOCKER" -eq 1 ]; then
    docker exec -e PGPASSWORD="${PGPASSWORD:-}" "$PG_CONTAINER" \
      psql -U "$DB_USER" -d "$db" -tAc "$sql"
  else
    psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$db" -tAc "$sql"
  fi
}

cleanup() {
  if [ "$USE_DOCKER" -eq 1 ]; then
    docker exec -e PGPASSWORD="${PGPASSWORD:-}" "$PG_CONTAINER" \
      dropdb -U "$DB_USER" --if-exists "$TEST_DB" >/dev/null 2>&1 || true
  else
    dropdb -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" --if-exists "$TEST_DB" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

cleanup
if [ "$USE_DOCKER" -eq 1 ]; then
  docker exec -e PGPASSWORD="${PGPASSWORD:-}" "$PG_CONTAINER" createdb -U "$DB_USER" "$TEST_DB"
  run_psql "$TEST_DB" "CREATE EXTENSION IF NOT EXISTS postgis;" >/dev/null
  docker exec -i -e PGPASSWORD="${PGPASSWORD:-}" "$PG_CONTAINER" \
    pg_restore -U "$DB_USER" -d "$TEST_DB" --no-owner --no-privileges < "$BACKUP_FILE"
else
  createdb -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" "$TEST_DB"
  run_psql "$TEST_DB" "CREATE EXTENSION IF NOT EXISTS postgis;" >/dev/null
  pg_restore -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$TEST_DB" --no-owner --no-privileges "$BACKUP_FILE"
fi

TABLES=("localities" "source_datasets" "aqi_observations" "score_snapshots" "market_benchmarks" "infrastructure_projects" "data_changelog_entries")

echo "Table | Source Count | Restored Count"
echo "------|--------------|---------------"
for tbl in "${TABLES[@]}"; do
  src_cnt=$(run_psql "$SRC_DB" "SELECT COUNT(*) FROM ${tbl};")
  dst_cnt=$(run_psql "$TEST_DB" "SELECT COUNT(*) FROM ${tbl};")
  echo "${tbl} | ${src_cnt} | ${dst_cnt}"
  if [ "$src_cnt" != "$dst_cnt" ]; then
    echo "ERROR: Row count mismatch on ${tbl} (${src_cnt} != ${dst_cnt})"
    exit 1
  fi
done

echo "Restore verification PASSED."
