from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "raw" / "historical" / "24H"

POLLUTANTS = [
    "PM2.5 (µg/m³)",
    "PM10 (µg/m³)",
    "NO2 (µg/m³)",
    "SO2 (µg/m³)",
    "CO (mg/m³)",
    "Ozone (µg/m³)",
]

print("=" * 90)
print("CPCB HISTORICAL AQI DATA INVENTORY")
print("=" * 90)

summary = []

for year_dir in sorted(DATA_DIR.iterdir()):
    if not year_dir.is_dir():
        continue

    for file in sorted(year_dir.glob("*.csv")):
        try:
            df = pd.read_csv(file)

            if "Timestamp" not in df.columns:
                print(f"\nWARNING: Timestamp column missing: {file}")
                continue

            timestamps = pd.to_datetime(df["Timestamp"], errors="coerce")
            valid_ts = timestamps.dropna()

            row_info = {
                "year": year_dir.name,
                "station": file.stem,
                "rows": len(df),
                "invalid_ts": int(timestamps.isna().sum()),
                "duplicate_ts": int(timestamps.duplicated().sum()),
                "start_date": valid_ts.min().strftime("%Y-%m-%d") if not valid_ts.empty else None,
                "end_date": valid_ts.max().strftime("%Y-%m-%d") if not valid_ts.empty else None,
            }

            for pollutant in POLLUTANTS:
                if pollutant in df.columns:
                    row_info[f"missing_{pollutant.split(' ')[0]}"] = int(df[pollutant].isna().sum())
                else:
                    row_info[f"missing_{pollutant.split(' ')[0]}"] = None

            summary.append(row_info)
        except Exception as exc:
            print(f"\nERROR reading {file}: {exc}")

if summary:
    summary_df = pd.DataFrame(summary)
    print(f"\nTotal files inventoried: {len(summary_df)}")
    print(summary_df.to_string(index=False))
else:
    print("\nNo CSV files found in:", DATA_DIR)
