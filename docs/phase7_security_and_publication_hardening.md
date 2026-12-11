# Phase 7 — Task 7.2: Security, Privacy, Licensing & Publication-Boundary Hardening

**Document ID:** `docs/phase7_security_and_publication_hardening.md`  
**Date:** `2026-12-11`  
**Scope:** Limited Controlled Pilot — 5 Canonical Ghaziabad Localities  

---

## 1. Backend Security Review & Hardening (Part A)

| Control | Implementation | Verification |
|---|---|---|
| **CORS Restrictions** | `backend/app/main.py` restricts `CORSMiddleware` to `settings.frontend_origin`, `allow_methods=["GET", "HEAD", "OPTIONS"]`, `allow_headers=["Content-Type", "Accept"]`, and `allow_credentials=False`. | Verified in code & tests |
| **Security Headers** | `security_and_limits_middleware` sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Permissions-Policy: geolocation=(), camera=(), microphone=()`. | Verified by `test_all_public_endpoints_security_headers_and_no_restricted_data` |
| **Request-Size Limit** | Rejects requests exceeding `MAX_REQUEST_BODY_BYTES` (`65536` bytes default) with `413 PAYLOAD_TOO_LARGE`. | Verified by `test_request_size_limit_enforced` |
| **Rate Limiting** | Sliding-window per-IP limiter (`RATE_LIMIT_RPM`, default `300` req/min) returning `429 RATE_LIMIT_EXCEEDED` with `Retry-After: 60`. | Verified by `test_rate_limiting_enforced` |
| **SQL Injection & Input Validation** | Parameterized SQLAlchemy/psycopg queries + FastAPI/Pydantic query bounds (`limit`, `offset`, `radius_km`, `year`) + sanitized `errors.py` handlers (no tracebacks or DB URLs). | Verified by `test_sql_injection_and_malformed_input_handling` |
| **DB Pooling & Timeout** | `backend/app/database/connection.py` configures `pool_size=5`, `max_overflow=10`, `pool_recycle=1800`, `pool_pre_ping=True`, and `statement_timeout=15000ms`. | Verified in code |
| **Production Secret & Docs Guard** | `Settings.validate_runtime_security()` fails fast in `APP_ENV=production` if `POSTGRES_PASSWORD` is empty/placeholder or `FRONTEND_ORIGIN` is `*`. `/docs`, `/redoc`, `/openapi.json` are disabled in production unless `ENABLE_API_DOCS=true`. | Verified by `test_production_config_rejects_empty_password_or_wildcard_cors` |
| **Dependency Vulnerabilities** | Frontend `npm audit --omit=dev` reports **0 vulnerabilities**. | Verified (`2026-12-11`) |

---

## 2. Automated Publication-Boundary Enforcement (Parts B & F)

Implemented in `backend/tests/test_phase7_security_and_publication_boundary.py` (alongside `tests/test_phase6_publication_controls.py` and `tests/test_health.py`):
- **All Public Endpoints Tested:** Iterates over all `28` public `/api/v1/*` routes (localities, compare, overview, all 8 indicator routes, all Phase 5 scoring routes, all Phase 6 real-estate routes, and `/sources`).
- **Sentinel Restricted-Data Fixtures:** Inserts identifiable `gated_pending_licensing` (`99acres_asking_prices_v1`) and `internal_only` (`MarketBenchmark`, `InfrastructureProject`) sentinel rows into PostgreSQL and asserts they **never** appear in any public API response.
- **Defense-in-Depth Hardening:** `GET /api/v1/real-estate/{locality_id}/infrastructure-milestones` now explicitly filters `sd.publication_eligibility IN ('public', 'public_with_attribution')` via `PUBLIC_ELIGIBILITY_VALUES`.
- **Phase 6 Track Verification:** Confirms `Track A (Public Product)` enforcement (`locality_asking_prices_exposed: false`, `SOURCE_NOT_CLEARED`, and `404` on deferred `/growth-outlook` and `/historical` routes).

---

## 3. Privacy Note (Part C)

- **Privacy-by-Default:** No third-party analytics/advertising trackers, no tracking cookies, and no user account registration for the pilot.
- **Anonymous Feedback:** Pilot usability feedback and issue reports are collected anonymously wherever practical. Any voluntarily shared contact details in moderated sessions are optional, used solely for coordination, accessible only to the project team, retained only for the pilot evaluation, and deletable upon request.
- **DPDP Framework Context:** Aligned with data-minimization and purpose-limitation principles under India's Digital Personal Data Protection (DPDP) framework; this note is an operational transparency measure and not a formal legal compliance certification.
- **Public Route:** Available at `/privacy` and `/terms` (`frontend/src/features/reports/TermsAndPrivacyPage.tsx`), linked in the persistent footer.

---

## 4. Public Sources, Licences, Attribution & Terms (Parts D & E)

- **Sources, Licences and Attribution Page (`/sources`):** Updated `frontend/src/features/reports/SourcesPage.tsx` with explicit licence and terms notices for:
  - **OpenStreetMap (ODbL 1.0)**
  - **Copernicus Sentinel-2 (ESA Copernicus Sentinel Data Terms)**
  - **Government & Institutional Sources:** CPCB / data.gov.in (Government Open Data License — India), NCRB / UP Police (district-level only), NHB RESIDEX & RBI HPI (city-level indices), NCRTC / DMRC official milestones, and explicit unresolved/restricted status for `99acres_asking_prices_v1` (`gated_pending_licensing`).
  - **Map Tiles & Libraries:** Configurable `VITE_MAP_TILE_URL` & `VITE_MAP_TILE_ATTRIBUTION` (`frontend/.env.example`), MapLibre GL JS (BSD-3-Clause), Plotly.js (MIT).
- **In-Map Attribution:** Added visible in-map attribution overlays inside both `InteractiveMap.tsx` and `ComparisonMap.tsx`.
- **Terms and Disclaimer Page (`/terms`):** Added `TermsAndPrivacyPage.tsx` stating all 7 required disclaimers (informational research tool, not property valuation, no investment/financial/legal advice, historical analysis does not guarantee future performance, data may be incomplete/delayed/approximate/unavailable, locality score ≠ individual property/building quality, independent verification required).

---

## 5. Verification Results & Gate 2 Verdict

- **Frontend Build & Lint (`npm run build && npm run lint`):** **Passed** (`✓ built in 786ms`, `0` ESLint errors)
- **Backend Security & Publication-Boundary Suite (`pytest tests/test_phase7_security_and_publication_boundary.py tests/test_phase6_publication_controls.py tests/test_health.py -v`):** **`12 passed, 1 warning in 44.26s`**

### Gate 2 — Security and Publication Safety: **PASS**
- No production secrets exposed; production config fails fast on insecure defaults.
- Restricted `99acres` and `internal_only` data (including `MarketBenchmark` and `InfrastructureProject` sentinel fixtures) are blocked at the backend repository, scoring, and API boundary across all `28` public endpoints.
- Public Sources, Licences and Attribution (`/sources`), in-map attribution, Terms and Disclaimer (`/terms`), and Privacy Note (`/privacy`) are live.
