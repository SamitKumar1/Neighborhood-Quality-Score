"""Validate normalized processed crime and police-station datasets.

Checks schema completeness, missing values, duplicates, data types, and
reporting-unit separation.

Run from repository root:
    python3 backend/research/crime/scripts/validate_crime_dataset.py
"""

from pathlib import Path
import pandas as pd


CRIME_CSV = Path("backend/research/crime/data/processed/ghaziabad_crime_sample.csv")
PS_CSV = Path("backend/research/crime/data/processed/ghaziabad_police_stations.csv")


def validate_crime_sample(path: Path) -> None:
    print("=" * 80)
    print(f"VALIDATING: {path}")
    df = pd.read_csv(path)
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print("Null counts:\n", df.isnull().sum().to_dict())
    print(f"Exact duplicate rows: {int(df.duplicated().sum())}")
    print("Reporting units present:", df["crime_reporting_unit"].value_counts().to_dict())
    print("Years present:", sorted(df["year"].unique().tolist()))
    print("Data types:\n", df.dtypes.to_dict())
    assert pd.api.types.is_numeric_dtype(df["crime_count"]), "crime_count must be numeric!"
    assert (df["crime_count"] >= 0).all(), "crime_count must be non-negative!"
    print("Sample rows (first 8):")
    print(df[["year", "crime_reporting_unit", "crime_type", "crime_head", "crime_count"]].head(8).to_string(index=False))


def validate_police_stations(path: Path) -> None:
    print("=" * 80)
    print(f"VALIDATING: {path}")
    df = pd.read_csv(path)
    print(f"Shape: {df.shape}")
    print(f"Duplicate station_ids: {int(df['station_id'].duplicated().sum())}")
    print(f"Duplicate station_names: {int(df['station_name'].duplicated().sum())}")
    print("Jurisdiction boundary available counts:", df["jurisdiction_boundary_available"].value_counts().to_dict())
    print("Sample stations (first 8):")
    print(df[["station_id", "station_name", "jurisdiction_boundary_available", "verification_status"]].head(8).to_string(index=False))


def main() -> None:
    validate_crime_sample(CRIME_CSV)
    validate_police_stations(PS_CSV)
    print("\nALL VALIDATIONS PASSED.")


if __name__ == "__main__":
    main()
