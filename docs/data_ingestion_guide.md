# Data Ingestion Guide

## 1. Environment & Database Setup

```bash
docker compose --env-file backend/.env up -d db --wait
cd backend && ./venv/bin/alembic upgrade head
```

## 2. Source & Contract Locations

- **Source Registry:** `data_contracts/source_registry.csv`
- **Canonical Contracts & Mappings:** `data_contracts/<domain>/`
- **Phase 2 Processed Datasets:** `backend/research/<domain>/`

## 3. Verified CLI Commands (run from `backend/`)

```bash
# Dry-run validation without writing to PostgreSQL
PYTHONPATH=. ./venv/bin/python -m app.ingestion.cli ingest all --dry-run

# Ingest all 10 domains (idempotent)
PYTHONPATH=. ./venv/bin/python -m app.ingestion.cli ingest all

# Ingest a single domain
PYTHONPATH=. ./venv/bin/python -m app.ingestion.cli ingest aqi \
  --input research/aqi/processed/historical_24h_consolidated.csv
```

The `all` target also idempotently loads the checked-in infrastructure project register and project-locality impact sample.

## 4. Validation, Staging, Transactions & Idempotency

- **Validation Outcomes:** `PASS`, `PASS_WITH_WARNINGS`, `QUARANTINED`, `REJECTED`.
- **Transactions:** Each pipeline writes staged batches inside an atomic SQLAlchemy transaction; exceptions roll back production writes and record `status='failed'` in `data_ingestion_runs`.
- **Idempotency:** PostgreSQL `INSERT ... ON CONFLICT DO NOTHING / DO UPDATE ... RETURNING id` prevents duplicate inserts on repeat runs.
- **Logs & Reconciliation:** JSON summaries written to `backend/logs/ingestion/`.
- **Backup Precaution:** Never run `docker compose down -v` against a database containing retained project data.
