"""Duplicate Listing Detection for Property-Level Real Estate Data (Task 2.8).

Deduplicates strictly on verified composite identity (listing_id + source, or
project/building + locality + area_sqft + area_basis + bedroom_count + property_type + listing_date)
— never solely on (price, area).

Run from repository root:
  backend/venv/bin/python backend/research/real_estate_prices/scripts/detect_duplicate_listings.py
"""

from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "backend" / "research" / "real_estate_prices"
INTERIM_DIR = BASE_DIR / "data" / "interim"


def deduplicate_listings(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Identify and remove duplicate listings while preserving provenance."""
    if df.empty:
        return df.copy(), {"input_rows": 0, "duplicates_removed": 0, "output_rows": 0}

    work = df.copy()
    if "listing_id" in work.columns and work["listing_id"].notna().any():
        deduped = work.drop_duplicates(subset=["source", "listing_id"], keep="first")
    else:
        key_cols = [
            c for c in (
                "source", "locality", "project_name", "property_type",
                "bedroom_count", "area_sqft", "area_basis", "listing_date", "source_url",
            )
            if c in work.columns
        ]
        deduped = work.drop_duplicates(subset=key_cols, keep="first")

    stats = {
        "input_rows": len(work),
        "duplicates_removed": len(work) - len(deduped),
        "output_rows": len(deduped),
    }
    return deduped, stats


def main() -> None:
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    raw_listings = INTERIM_DIR / "listings_raw.csv"
    if not raw_listings.exists():
        print("No listing-level file at data/interim/listings_raw.csv; skipping deduplication.")
        return
    df = pd.read_csv(raw_listings)
    deduped, stats = deduplicate_listings(df)
    deduped.to_csv(INTERIM_DIR / "listings_deduped.csv", index=False)
    print("Deduplication summary:", stats)


if __name__ == "__main__":
    main()
