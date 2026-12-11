# Neighbourhood Quality Score (Ghaziabad V1 Pilot)

An evidence-backed, transparent FastAPI + PostGIS + React/TypeScript platform for exploring neighbourhood quality across five canonical Ghaziabad pilot localities (**Vasundhara**, **Vaishali**, **Indirapuram**, **Pratap Vihar**, **Mohan Nagar**).

> **Scope & Governance Notice:** This is a limited demonstration/pilot scope—not comprehensive NCR coverage, not a property valuation, and not investment advice. `99acres` asking prices and deferred ML experiments remain strictly internal (Track B) and are blocked at the API boundary.

## Architecture

- `backend/` — FastAPI (`/api/v1/*`), SQLAlchemy/GeoAlchemy2, Alembic migrations, Phase 5 scoring (`v0.1-frozen`), Phase 6 publication policy, and Phase 7 operational CLI (`ops_cli.py`).
- `frontend/` — React 19 + TypeScript + Vite + Tailwind CSS + MapLibre GL + Plotly.js.
- `config/` — Frozen methodology (`scoring_spec_v0_1.json`), indicator eligibility (`indicator_eligibility_v1.json`), and Phase 6 readiness config.
- `scripts/` — Reproducible local demo (`demo_local.sh`), backup & restore verification (`backup_db.sh`, `restore_verify_db.sh`), and uptime/latency monitor (`health_monitor.py`).
- `docs/` — Phase 1–8 architecture, methodology, backtest, release readiness, runbook, and governance reports.

## Reproducible Local Demo

1. Copy `.env.example` to `.env` and `frontend/.env.example` to `frontend/.env`, setting a local `POSTGRES_PASSWORD`.
2. Initialize PostgreSQL/PostGIS, apply Alembic migrations, and run pre-publication quality checks:
   ```bash
   ./scripts/demo_local.sh
   ```
3. Start the FastAPI backend:
   ```bash
   cd backend && ./venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
4. Start the React frontend:
   ```bash
   cd frontend && npm run dev
   ```
5. Open `http://localhost:5173`.

## Verification Commands

- **Backend Phase 7 & 8 Regression:**
  ```bash
  cd backend && ./venv/bin/pytest \
    tests/test_phase8_golden_regression_and_anchors.py \
    tests/test_phase7_security_and_publication_boundary.py \
    tests/test_phase7_ops_and_kill_switch.py \
    tests/test_phase7_e2e_and_failure_states.py \
    tests/test_phase6_publication_controls.py \
    tests/test_health.py -v
  ```
- **Frontend Build & Lint:**
  ```bash
  cd frontend && npm run build && npm run lint
  ```
- **Backup & Restore Verification:**
  ```bash
  ./scripts/backup_db.sh ./backups
  ./scripts/restore_verify_db.sh ./backups/<dump-file>.dump
  ```

## Key Documentation
- [Phase 7 Completion & Portfolio Report](docs/phase7_completion_report.md)
- [Phase 8 Completion Report](docs/phase8_completion_report.md)
- [Phase 8 Release Decision & Governance](docs/phase8_release_decision.md)
- [Operational Runbook](docs/phase7_runbook.md)
- [Data As-Of Inventory](docs/phase7_data_as_of_inventory.md)
