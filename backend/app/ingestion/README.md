# NQS Ingestion Package (`backend/app/ingestion/`)

Modular, idempotent, provenance-aware ingestion framework connecting Phase 2 processed datasets (`backend/research/`) to PostgreSQL 16 + PostGIS 3.4 via Task 3.3 data contracts (`data_contracts/`).

## Quick Commands (run from `backend/`)

```bash
# Dry-run validation across all datasets (no production writes)
PYTHONPATH=. ./venv/bin/python -m app.ingestion.cli ingest all --dry-run

# Full idempotent ingestion of all 10 domains
PYTHONPATH=. ./venv/bin/python -m app.ingestion.cli ingest all

# Single pipeline example
PYTHONPATH=. ./venv/bin/python -m app.ingestion.cli ingest healthcare \
  --input research/schools_healthcare/data/processed/healthcare_facilities.csv
```

Logs and JSON reconciliation reports are written to `backend/logs/ingestion/`.
