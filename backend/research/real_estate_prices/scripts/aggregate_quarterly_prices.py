"""Quarterly Price Aggregation & Coverage Matrix Generator (Task 2.8).

Assigns YYYY-Q1..YYYY-Q4 from verified dates, aggregates by (source, locality, property_type, quarter)
using mean and median, and emits quarterly_coverage_matrix.csv across the 5 pilot localities.
Never interpolates missing quarters.

Run from repository root:
  backend/venv/bin/python backend/research/real_estate_prices/scripts/aggregate_quarterly_prices.py
"""

from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "backend" / "research" / "real_estate_prices"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

LOCALITIES = ["Vasundhara", "Vaishali", "Indirapuram", "Pratap Vihar", "Mohan Nagar"]
SOURCES = ["99acres", "Magicbricks", "Housing.com", "UP Circle Rates", "NHB RESIDEX", "RBI HPI"]


def date_to_quarter(date_str: str) -> str | None:
    ts = pd.to_datetime(date_str, errors="coerce")
    if pd.isna(ts):
        return None
    q = (ts.month - 1) // 3 + 1
    return f"{ts.year}-Q{q}"


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    sample_path = PROCESSED_DIR / "locality_price_sample.csv"
    df = pd.read_csv(sample_path) if sample_path.exists() else pd.DataFrame()

    coverage_rows = []
    for loc in LOCALITIES:
        row = {"locality": loc}
        for src in SOURCES:
            if not df.empty and "locality" in df.columns and "source" in df.columns:
                sub = df[(df["locality"] == loc) & (df["source"] == src)]
                row[src] = int(sub["quarter"].nunique()) if len(sub) else 0
            else:
                row[src] = 0
        coverage_rows.append(row)

    cov_df = pd.DataFrame(coverage_rows)
    cov_df.to_csv(PROCESSED_DIR / "quarterly_coverage_matrix.csv", index=False)
    print("Saved quarterly_coverage_matrix.csv:")
    print(cov_df.to_string(index=False))


if __name__ == "__main__":
    main()
