"""Normalize historical real-estate price datasets (Task 2.8 & 2.8B).

Ingests verified extracted data from data/interim/ and data/raw/ into strictly separated schemas
under data/processed/:
  - locality_price_sample.csv (required 6-column schema)
  - locality_price_extended.csv (extended metadata schema)
  - market_benchmark_series.csv (NHB RESIDEX Ghaziabad + RBI HPI Delhi 2010-11=100)
  - circle_rate_series.csv (UP Circle Rate benchmark series — header-only until OCR of scanned PDFs)

Never fabricates or interpolates missing observations.

Run from repository root:
  backend/venv/bin/python backend/research/real_estate_prices/scripts/normalize_price_data.py
"""

from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "backend" / "research" / "real_estate_prices"
RAW_DIR = BASE_DIR / "data" / "raw"
INTERIM_DIR = BASE_DIR / "data" / "interim"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

SQM_TO_SQFT = 10.7639

SAMPLE_COLUMNS = [
    "locality",
    "quarter",
    "average_price_per_sqft",
    "source",
    "price_type",
    "collection_date",
]

EXTENDED_COLUMNS = SAMPLE_COLUMNS + [
    "property_type",
    "area_basis",
    "sample_count",
    "median_price_per_sqft",
    "min_price_per_sqft",
    "max_price_per_sqft",
    "geographic_resolution",
    "source_url",
    "observation_period",
    "confidence",
    "notes",
]

BENCHMARK_COLUMNS = [
    "index_name",
    "geography",
    "geographic_resolution",
    "base_year",
    "quarter",
    "index_value",
    "price_basis",
    "source_url",
    "collection_date",
]

CIRCLE_RATE_COLUMNS = [
    "locality",
    "sro_office",
    "property_category",
    "road_width_band",
    "effective_date",
    "rate_per_sqm",
    "rate_per_sqft_converted",
    "unit_original",
    "source_document",
    "collection_date",
]


def sqm_to_sqft(rate_per_sqm: float) -> float:
    """Convert ₹/sq m to ₹/sq ft using exact factor 10.7639."""
    return round(float(rate_per_sqm) / SQM_TO_SQFT, 2)


def time_mm_yyyy_to_quarter(mm_yyyy: str) -> str | None:
    """Convert RBI TIME string like '03/2025' -> '2025-Q1'."""
    parts = str(mm_yyyy).strip().split("/")
    if len(parts) != 2:
        return None
    month, year = int(parts[0]), int(parts[1])
    q = (month - 1) // 3 + 1
    return f"{year}-Q{q}"


def build_locality_series() -> tuple[pd.DataFrame, pd.DataFrame]:
    files = sorted(INTERIM_DIR.glob("99acres_*_extracted.csv"))
    if not files:
        return pd.DataFrame(columns=SAMPLE_COLUMNS), pd.DataFrame(columns=EXTENDED_COLUMNS)

    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    for col in ("sample_count", "median_price_per_sqft", "min_price_per_sqft", "max_price_per_sqft"):
        if col not in df.columns:
            df[col] = pd.NA

    ext = df[EXTENDED_COLUMNS].copy()
    sample = df[SAMPLE_COLUMNS].copy()
    return sample, ext


def build_market_benchmarks() -> pd.DataFrame:
    rows = []

    # 1. NHB RESIDEX Ghaziabad (Base Year FY 2017-18=100)
    nhb_path = INTERIM_DIR / "nhb_residex_ghaziabad_extracted.csv"
    if nhb_path.exists():
        nhb = pd.read_csv(nhb_path)
        for _, r in nhb.iterrows():
            rows.append({
                "index_name": f"NHB RESIDEX ({r['series_type']})",
                "geography": "Ghaziabad",
                "geographic_resolution": "city",
                "base_year": r["base_year"],
                "quarter": r["quarter"],
                "index_value": r["composite_index"],
                "price_basis": "assessment_valuation" if r["series_type"] == "HPI@Assessment" else "under_construction_market_survey",
                "source_url": r["source_url"],
                "collection_date": r["collection_date"],
            })

    # 2. RBI HPI Delhi (Base Year 2010-11=100) from DBIE SDMX CSV
    rbi_path = RAW_DIR / "rbi_hpi" / "rbi_hpi_2010_11.csv"
    if rbi_path.exists():
        rbi = pd.read_csv(rbi_path, sep="|", skiprows=1)
        delhi = rbi[(rbi["CENTER"] == "Delhi") & (rbi["BASE PERIOD"] == "Base : 2010-11 = 100")].copy()
        for _, r in delhi.iterrows():
            q = time_mm_yyyy_to_quarter(r["TIME"])
            if not q:
                continue
            rows.append({
                "index_name": "RBI HPI (2010-11=100)",
                "geography": "Delhi",
                "geographic_resolution": "city",
                "base_year": "2010-11=100",
                "quarter": q,
                "index_value": round(float(r["VALUE in ACTUALS"]), 4),
                "price_basis": "registered_housing_transactions",
                "source_url": "https://data.rbi.org.in/DBIE/#/dbie/dataquery_enhanced",
                "collection_date": "2026-12-06",
            })

    if not rows:
        return pd.DataFrame(columns=BENCHMARK_COLUMNS)
    out = pd.DataFrame(rows, columns=BENCHMARK_COLUMNS)
    return out.sort_values(["index_name", "quarter"]).reset_index(drop=True)


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    sample, ext = build_locality_series()
    sample.to_csv(PROCESSED_DIR / "locality_price_sample.csv", index=False)
    ext.to_csv(PROCESSED_DIR / "locality_price_extended.csv", index=False)

    benchmarks = build_market_benchmarks()
    benchmarks.to_csv(PROCESSED_DIR / "market_benchmark_series.csv", index=False)

    # Scanned image PDFs require OCR before verified numeric extraction
    pd.DataFrame(columns=CIRCLE_RATE_COLUMNS).to_csv(PROCESSED_DIR / "circle_rate_series.csv", index=False)

    print(
        f"Normalized outputs: locality_price_sample={len(sample)} rows, "
        f"market_benchmark_series={len(benchmarks)} rows, circle_rate_series=0 rows (scanned PDFs)."
    )


if __name__ == "__main__":
    main()
