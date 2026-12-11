# Phase 7 — Task 7.3: Hosting Decision & Public-Data Architecture Evaluation

**Document ID:** `docs/phase7_hosting_decision.md`  
**Date:** `2026-12-11`  
**Scope:** Limited Controlled Pilot — 5 Canonical Ghaziabad Localities (`Vasundhara`, `Vaishali`, `Indirapuram`, `Pratap Vihar`, `Mohan Nagar`)

---

## 1. Hosting Comparison (Part A)

Evaluated for a small, mostly static 5-locality dataset with PostgreSQL 16 + PostGIS 3.4, FastAPI backend, and React static frontend over a **3-month limited controlled pilot**:

| Criterion | Option 1 (Free Tier): Render Free Web + Supabase Free DB + Cloudflare Pages | Option 2 (Low-Cost Paid — **Selected**): Hetzner CX22 / DigitalOcean Droplet (2 vCPU, 4 GB RAM) + Cloudflare Pages/Proxy |
|---|---|---|
| **PostGIS support** | Supabase supports PostGIS 3.x natively. | Full control via official `postgis/postgis:16-3.4-alpine` Docker image. |
| **Database persistence** | Persists while active, but subject to **inactivity pausing after 7 days** on Supabase Free. | Full persistent SSD volume across restarts and redeployments. |
| **Free-tier expiry / deletion** | **FAILS mandatory rule:** Render Free spins down after 15 min inactivity; Supabase Free pauses after 7 days inactivity and can archive/delete inactive projects. | No inactivity deletion or trial expiry. |
| **Cold starts** | **30–60s cold start** on Render Free after 15 min idle (poor usability for pilot participants). | **0s cold start** (always-warm Uvicorn + PostgreSQL container). |
| **Backups** | No automated point-in-time recovery on free tier; manual `pg_dump` only. | Automated daily `pg_dump` cron + off-instance encrypted backup storage + tested restore. |
| **Custom domain & HTTPS** | Included via Cloudflare Pages + Render custom domain. | Included via Cloudflare Proxy / Caddy / Let's Encrypt TLS. |
| **Frontend hosting** | Cloudflare Pages (free, global CDN, custom domain). | Cloudflare Pages (free static CDN) or Nginx container on VPS. |
| **Backend hosting** | 512 MB RAM limit on Render Free (tight for pandas/numpy/shapely). | 4 GB RAM comfortably runs FastAPI + PostgreSQL/PostGIS + Nginx. |
| **Expected pilot-period cost** | \$0/month (unacceptable sleep/deletion risk). | **~\$4.50–\$6.00/month** (~\$15–\$18 total for 3-month pilot) + \$0 Cloudflare Pages. |

### Selected Provider & Exit Plan
- **Selected Architecture:** **Low-cost single-node VPS (`docker-compose.prod.yml` running PostGIS 16 + FastAPI/Uvicorn + Nginx) + optional Cloudflare Pages/DNS TLS**.
- **Risks & Limitations:** Single-node SPOF (mitigated by daily `pg_dump` backups and tested restore procedure; acceptable for a non-commercial controlled usability pilot).
- **Exit Plan:** All services are containerized (`backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.prod.yml`) with standard `pg_dump` SQL/custom-format backups, allowing migration to any managed PostgreSQL + container host in under 30 minutes.

---

## 2. Simpler Public-Data Architecture Evaluation (Part B)

### Alternative Evaluated
`Raw sources -> PostgreSQL/PostGIS -> approved scoring/export -> precomputed static JSON -> cached public endpoints -> React`

### Decision: **Adopted Hybrid Model (Live FastAPI + PostGIS with In-Memory Cache + DB-Backed Kill-Switch)**
- **Why not pure static JSON files?** Pure static JSON exports cannot immediately suppress an individual locality score, indicator, or dataset without regenerating and redeploying static artifacts or invalidating CDN edges.
- **Adopted Hybrid Approach:**
  1. Heavy analytical computations (`sensitivity`, `geographic_uncertainty`) are cached in-process (`ScoringService` caches) for fast, predictable public reads (`<5ms` cached).
  2. Every public read of scores, indicators, or datasets checks the lightweight `publication_overrides` table (kill switch) in PostgreSQL **before** returning data, and toggling any override via `ops_cli.py` clears in-process caches immediately without redeployment.
  3. All `99acres` and internal ML data remain isolated in Track B (`publication_eligibility` + SQL views).
