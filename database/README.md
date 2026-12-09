# Database Setup & Operations Guide

The project uses **PostgreSQL 16 + PostGIS 3.4** for persistent storage and spatial operations. `database/init.sql` is mounted into the Docker container and runs only when the data volume is first initialized. All schema DDL is managed through **Alembic** migrations in `backend/alembic/`.

## 1. Prerequisites

- Docker & Docker Compose
- Python 3.13+ with `backend/venv` (dependencies in `backend/requirements.txt`)

## 2. Environment Variables

Copy `.env.example` to `.env` at the repository root (or configure `backend/.env`) and set local credentials:

- `POSTGRES_DB` (default `neighbourhood_score`)
- `POSTGRES_USER`
- `POSTGRES_PASSWORD` (required by `docker-compose.yml`)
- `POSTGRES_PORT` (default `5432`)
- `DATABASE_URL` (optional override; normalized automatically to `postgresql+psycopg://`)

Never commit `.env` or real credentials.

## 3. Start PostgreSQL & Enable PostGIS

```bash
docker compose --env-file backend/.env up -d db
```

On first volume initialization, `database/init.sql` enables `postgis`, `postgis_topology`, and `pgcrypto`.

## 4. Run Alembic Migrations

```bash
cd backend
./venv/bin/alembic upgrade head
```

Check current revision:

```bash
cd backend
./venv/bin/alembic current
```

## 5. Schema Verification

Verify extensions and application tables:

```bash
docker compose --env-file backend/.env exec db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dt"
```

The canonical SQL DDL exported from Alembic is also recorded in `database/schema.sql`.

## 6. Local Development Reset (Destructive — Local Disposable DB Only)

> **Warning:** `docker compose down -v` permanently deletes the PostgreSQL Docker volume and all stored data. Use this command **only** on disposable local development/test databases — never against any database containing data you intend to retain.

To wipe a disposable local Docker volume and re-initialize from a clean state:

```bash
docker compose --env-file backend/.env down -v
docker compose --env-file backend/.env up -d db
cd backend && ./venv/bin/alembic upgrade head
```

## 7. Run Database & Backend Tests

```bash
cd backend
./venv/bin/pytest -q
```
