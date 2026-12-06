"""Validate Real Estate Price Datasets & Export Data Quality Report (Task 2.8).

Checks schema integrity, allowed price_type values, quarter format (YYYY-QN),
and produces data/processed/data_quality_report.csv.

Run from repository root:
  backend/venv/bin/python backend/research/real_estate_prices/scripts/validate_price_dataset.py
"""

from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "backend" / "research" / "real_estate_prices"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

ALLOWED_PRICE_TYPES = {"asking_price", "transaction_price", "circle_rate", "housing_price_index"}


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    files = [
        "locality_price_sample.csv",
        "locality_price_extended.csv",
        "market_benchmark_series.csv",
        "circle_rate_series.csv",
    ]
    dq_rows = []
    for fname in files:
        fpath = PROCESSED_DIR / fname
        if not fpath.exists():
            dq_rows.append({"dataset": fname, "rows": 0, "columns": 0, "invalid_quarters": 0, "invalid_price_types": 0, "status": "MISSING"})
            continue
        df = pd.read_csv(fpath)
        invalid_q = 0
        invalid_pt = 0
        if "quarter" in df.columns and len(df):
            invalid_q = int((~df["quarter"].astype(str).str.match(r"^\d{4}-Q[1-4]$")).sum())
        if "price_type" in df.columns and len(df):
            invalid_pt = int((~df["price_type"].isin(ALLOWED_PRICE_TYPES)).sum())

        dq_rows.append({
            "dataset": fname,
            "rows": len(df),
            "columns": len(df.columns),
            "invalid_quarters": invalid_q,
            "invalid_price_types": invalid_pt,
            "status": "HEADER_ONLY_PENDING_MANUAL_EXPORT" if len(df) == 0 else ("PASS" if invalid_q == 0 and invalid_pt == 0 else "FAIL"),
        })

    dq_df = pd.DataFrame(dq_rows)
    dq_df.to_csv(PROCESSED_DIR / "data_quality_report.csv", index=False)
    print("Saved data_quality_report.csv:")
    print(dq_df.to_string(index=False))


if __name__ == "__main__":
    main()
