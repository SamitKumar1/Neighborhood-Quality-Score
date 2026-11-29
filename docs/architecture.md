# Architecture

## Technology stack

- **Frontend:** React 19, TypeScript, Vite, React Router, and Tailwind CSS 4 (`frontend/package.json`).
- **Backend:** Python, FastAPI, Pydantic, SQLAlchemy, Alembic, and psycopg (`backend/requirements.txt`).
- **Database:** PostgreSQL 16 with PostGIS 3.4, provisioned through Docker Compose (`docker-compose.yml`).
- **Configuration:** environment variables loaded from a local `.env`; `.env.example` documents required settings.
- **Tests/tooling:** pytest and httpx are listed for backend tests; frontend scripts include build and lint.

## System shape

- **Frontend (`frontend/`)** — presentation, page layouts, reusable UI components, and typed API clients.
- **Backend (`backend/app/`)** — HTTP API, configuration, database access, domain models, request/response schemas, and scoring/data services.
- **PostgreSQL/PostGIS (`database/`, accessed by `backend/app/database/`)** — persistent source observations and geographic entities as the data model is implemented. The root folder contains initialization/DB notes; the backend folder contains application connectivity code.
- **Documentation (`docs/`)** — product scope, indicator contracts, scoring rules, data provenance, and decisions.

## Request and data flow

The frontend communicates with the backend over HTTP using JSON API requests and responses. The frontend owns presentation, navigation, and typed API clients; it does not connect directly to PostgreSQL. FastAPI routes validate requests and delegate domain work to services. Services validate/transform source observations, persist through SQLAlchemy, and calculate scores using the documented methodology. Pydantic schemas define API input/output shapes. Responses should include score components, source/reference metadata, reference period, and coverage context.

Database connectivity is configured by environment variables and implemented in `backend/app/database/connection.py`. SQLAlchemy/psycopg connects the backend to the PostgreSQL service. Docker Compose exposes the database locally and mounts `database/init.sql` for first-volume initialization; subsequent schema changes should use Alembic migrations. PostGIS supports spatial data and operations. Keep credentials out of committed files.

## Local runtime

`docker-compose.yml` currently provides PostgreSQL/PostGIS. Backend and frontend are run from their own project directories during development. Configuration belongs in environment variables; `.env.example` documents local settings without containing secrets.

## Design constraints

- Keep scoring logic independent of HTTP handlers.
- Keep source provenance and reference periods attached to indicator values.
- Version scoring configuration so results remain reproducible.
- Treat geographic boundary and indicator changes as explicit data/version decisions.
