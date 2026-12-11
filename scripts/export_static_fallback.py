#!/usr/bin/env python3
"""Export a publication-eligible, zero-DB-dependency static/read-only fallback site."""

from datetime import datetime, timezone
import html
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from fastapi.testclient import TestClient
from app.main import app

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "static_fallback"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    client = TestClient(app)

    snapshot = {
        "snapshot_type": "READ_ONLY_STATIC_FALLBACK",
        "snapshot_generated_at": datetime.now(timezone.utc).isoformat(),
        "methodology_version": "v0.1-frozen",
        "note": "Read-only static archive. Does not reflect live updates.",
        "localities": client.get("/api/v1/localities").json(),
        "current_scores": client.get("/api/v1/scores/current").json(),
        "future_infrastructure": client.get("/api/v1/scores/future").json(),
        "comparison": client.get(
            "/api/v1/localities/compare?ids=vasundhara,vaishali,indirapuram,pratap-vihar,mohan-nagar"
        ).json(),
        "market_benchmarks": client.get("/api/v1/real-estate/market-benchmarks").json(),
        "sources": client.get("/api/v1/sources").json(),
        "changelog": client.get("/api/v1/changelog").json(),
    }

    raw_json = json.dumps(snapshot, indent=2)
    lowered = raw_json.lower()
    for forbidden in ("price_per_sqft", "predicted_appreciation", "shap_values", "circle_rate_value"):
        if forbidden in lowered:
            raise RuntimeError(f"Forbidden field '{forbidden}' detected in static fallback export!")

    (OUT_DIR / "public_snapshot.json").write_text(raw_json + "\n")

    score_rows = []
    for s in snapshot["current_scores"]:
        rng = (
            f"{s['sensitivity_min']}–{s['sensitivity_max']}"
            if s.get("sensitivity_min") is not None
            else "Suppressed"
        )
        score_val = str(s["central_score"]) if s.get("central_score") is not None else "Suppressed"
        score_rows.append(
            f"<tr><td><strong>{html.escape(s['locality_name'])}</strong></td>"
            f"<td>{html.escape(score_val)}</td>"
            f"<td>{html.escape(rng)}</td>"
            f"<td>{html.escape(s['publication_state'])}</td>"
            f"<td>{html.escape(s['coordinate_confidence'])}</td></tr>"
        )

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Neighbourhood Quality Score — Read-Only Static Archive</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; color: #0f172a; line-height: 1.5; }}
    .banner {{ background: #fef3c7; border: 1px solid #f59e0b; padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1.5rem; font-size: 0.9rem; }}
    table {{ width: 100%; border-collapse: collapse; margin: 1rem 0 2rem; font-size: 0.9rem; }}
    th, td {{ border: 1px solid #cbd5e1; padding: 0.5rem 0.75rem; text-align: left; }}
    th {{ background: #f1f5f9; }}
    footer {{ border-top: 1px solid #e2e8f0; padding-top: 1rem; margin-top: 2rem; font-size: 0.8rem; color: #475569; }}
  </style>
</head>
<body>
  <h1>Neighbourhood Quality Score (Ghaziabad V1 Pilot)</h1>
  <div class="banner">
    <strong>Read-Only Static Snapshot</strong> • Generated: <code>{html.escape(snapshot['snapshot_generated_at'])}</code> • Methodology: <code>v0.1-frozen</code>.<br/>
    This archived view is read-only and does not reflect live updates. Not a property valuation, investment recommendation, or NCR-wide survey.
  </div>

  <h2>1. Current Neighbourhood Quality Scores (5 Canonical Pilot Localities)</h2>
  <p>Includes Air Quality, Green Environment, Education, Healthcare, and Operational Transit. <strong>Water Availability</strong> and <strong>Power Reliability</strong> are <code>SOURCE_UNAVAILABLE</code> (excluded, never zero-imputed).</p>
  <table>
    <thead><tr><th>Locality</th><th>Central Score</th><th>Sensitivity Range (S0–S4)</th><th>Publication State</th><th>Coord. Confidence</th></tr></thead>
    <tbody>{''.join(score_rows)}</tbody>
  </table>

  <h2>2. Future Infrastructure &amp; Real-Estate Context</h2>
  <ul>
    <li><strong>Future Infrastructure:</strong> Categorical evidence summary only (<code>CATEGORICAL_EVIDENCE_SUMMARY_ONLY</code>); numerical score suppressed (<code>INFRA-08</code>/<code>09</code> lack DPR geometry).</li>
    <li><strong>Real Estate (Track A):</strong> City-level NHB RESIDEX (Ghaziabad) and RBI HPI (Delhi) only ({snapshot['market_benchmarks']['count']} benchmark records). <code>99acres</code> asking prices remain gated (Track B) and are excluded.</li>
    <li><strong>Full Machine-Readable Public Snapshot:</strong> <a href="./public_snapshot.json">public_snapshot.json</a></li>
  </ul>

  <footer>
    Data Attribution: © OpenStreetMap contributors (ODbL) • Contains modified Copernicus Sentinel-2 data • CPCB • NCRB • NHB RESIDEX • RBI HPI • NCRTC/DMRC.<br/>
    Code Licence: MIT (does not grant rights to third-party data).
  </footer>
</body>
</html>
"""
    (OUT_DIR / "index.html").write_text(html_doc)
    print(f"Exported static fallback to {OUT_DIR} ({len(raw_json)} bytes JSON)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
