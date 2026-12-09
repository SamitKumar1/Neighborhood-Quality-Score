# API Documentation (`/api/v1`)

**Base URL:** `http://127.0.0.1:8000/api/v1`  
**Interactive Docs:** `http://127.0.0.1:8000/docs` (`OpenAPI`: `/openapi.json`)

## 1. Endpoints

| Endpoint | Description | Key Query Params |
|---|---|---|
| `GET /api/v1/health` | Service health check | — |
| `GET /api/v1/localities` | List 5 canonical pilot localities | — |
| `GET /api/v1/localities/compare` | Side-by-side comparison | `ids` (1–5 comma-separated codes) |
| `GET /api/v1/localities/{id}` | Canonical locality metadata & availability | — |
| `GET /api/v1/localities/{id}/overview` | Multi-domain locality overview | — |
| `GET /api/v1/localities/{id}/aqi` | Station-level AQI context & observations | `pollutant`, `start_date`, `end_date`, `limit`, `offset` |
| `GET /api/v1/localities/{id}/schools` | Nearby education facilities | `radius_km`, `category`, `limit`, `offset` |
| `GET /api/v1/localities/{id}/healthcare` | Nearby healthcare facilities | `radius_km`, `category`, `limit`, `offset` |
| `GET /api/v1/localities/{id}/green-cover` | Sentinel-2 NDVI & OSM green spaces | `start_date`, `end_date`, `limit`, `offset` |
| `GET /api/v1/localities/{id}/transit` | Operational transit & road proximity | `infrastructure_type` |
| `GET /api/v1/localities/{id}/crime` | Ghaziabad district/city macro crime context | `year`, `crime_category`, `limit`, `offset` |
| `GET /api/v1/localities/{id}/property-prices` | Eligible market benchmarks (`99acres` gated) | — |
| `GET /api/v1/sources` | Public-safe dataset provenance & eligibility | — |

## 2. Example Requests

```bash
curl http://127.0.0.1:8000/api/v1/localities
curl http://127.0.0.1:8000/api/v1/localities/vasundhara/overview
curl "http://127.0.0.1:8000/api/v1/localities/compare?ids=vasundhara,vaishali,indirapuram,pratap-vihar,mohan-nagar"
```

## 3. Error Responses & Safeguards

- `400`: Invalid parameter (`start_date > end_date`, `CO`/`O3` 24H AQI filter, `>5` comparison IDs).
- `404`: Unknown locality code.
- **99acres Gate:** `property-prices`, `overview`, and `compare` return `locality_prices_status = "SOURCE_NOT_CLEARED"` with `eligible_locality_observations = []`.
- **Disclosures:** `Mohan Nagar` retains `coordinate_confidence = "low"`; `Pratap Vihar` retains `>5 km` weak AQI coverage warning; `Water` and `Power` return `UNAVAILABLE`.
