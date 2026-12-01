from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

FILES = {
    "24H": BASE_DIR / "raw/historical/24H/2022/vasundhara.csv",
    "1H": BASE_DIR / "raw/historical/1H/2022/vasundhara.csv",
}

POLLUTANTS = [
    "PM2.5 (µg/m³)",
    "PM10 (µg/m³)",
    "NO2 (µg/m³)",
    "SO2 (µg/m³)",
    "CO (mg/m³)",
    "Ozone (µg/m³)",
]

datasets = {}

for frequency, path in FILES.items():
    print(f"\n{'=' * 60}")
    print(f"VALIDATING {frequency}")
    print(f"{'=' * 60}")

    df = pd.read_csv(path)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    datasets[frequency] = df

    print("Total records:", len(df))
    print("Invalid timestamps:", df["Timestamp"].isna().sum())
    print("Duplicate timestamps:", df["Timestamp"].duplicated().sum())
    print("First timestamp:", df["Timestamp"].min())
    print("Last timestamp:", df["Timestamp"].max())

    print("\nPollutant missingness:")
    for col in POLLUTANTS:
        if col in df.columns:
            missing = df[col].isna().sum()
            pct = (missing / len(df)) * 100 if len(df) else 0
            print(f"  {col}: {missing} missing ({pct:.1f}%)")
        else:
            print(f"  {col}: COLUMN NOT FOUND")
