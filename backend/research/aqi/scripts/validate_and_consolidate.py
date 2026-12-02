import calendar
import re
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "raw" / "historical" / "24H"
PROCESSED_DIR = BASE_DIR / "processed"
CONSOLIDATED_FILE = PROCESSED_DIR / "historical_24h_consolidated.csv"
REPORT_FILE = PROCESSED_DIR / "historical_24h_validation_report.csv"

KEY_POLLUTANTS = [
    "PM2.5 (µg/m³)",
    "PM10 (µg/m³)",
    "NO2 (µg/m³)",
    "SO2 (µg/m³)",
    "CO (mg/m³)",
    "Ozone (µg/m³)",
    "NH3 (µg/m³)",
]


def standardize_station_name(stem: str) -> str:
    """Normalize station filename stem into a consistent display name."""
    cleaned = re.sub(r"\s+", " ", stem.strip())
    if cleaned.islower():
        return cleaned.title()
    return cleaned


def make_station_id(station_name: str) -> str:
    """Generate a stable snake_case station identifier."""
    return re.sub(r"[^a-z0-9]+", "_", station_name.lower()).strip("_")


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # ========================================================
    # 1. DISCOVER FILES
    # ========================================================
    files = []
    for year_dir in sorted(DATA_DIR.iterdir()):
        if year_dir.is_dir():
            files.extend(sorted(year_dir.glob("*.csv")))

    total_files = len(files)
    all_data = []
    report_rows = []
    failed_files = []

    # ========================================================
    # 2. READ, STANDARDIZE & VALIDATE EACH FILE
    # ========================================================
    for file_path in files:
        year_str = file_path.parent.name
        try:
            df = pd.read_csv(file_path, na_values=["NA", "N/A", ""])

            if "Timestamp" not in df.columns:
                failed_files.append(f"{file_path}: missing 'Timestamp' column")
                continue

            station_name = standardize_station_name(file_path.stem)
            station_id = make_station_id(station_name)

            timestamps = pd.to_datetime(df["Timestamp"], errors="coerce")
            valid_ts = timestamps.dropna()

            # Coerce numeric pollutant columns without mutating original NaNs.
            value_cols = [col for col in df.columns if col != "Timestamp"]
            negative_count = 0
            for col in value_cols:
                numeric_series = pd.to_numeric(df[col], errors="coerce")
                df[col] = numeric_series
                negative_count += int((numeric_series < 0).sum())

            # Standardize metadata columns at the front.
            df = df.rename(columns={"Timestamp": "timestamp"})
            df.insert(0, "station_id", station_id)
            df.insert(1, "station_name", station_name)
            df.insert(2, "year", int(year_str) if year_str.isdigit() else year_str)
            df.insert(3, "date", timestamps.dt.strftime("%Y-%m-%d"))
            df["source_file"] = str(file_path.relative_to(BASE_DIR))

            unique_dates = int(timestamps.dt.date.nunique(dropna=True))
            expected_days = (
                366 if (year_str.isdigit() and calendar.isleap(int(year_str))) else 365
            )

            report_entry = {
                "year": year_str,
                "station_id": station_id,
                "station_name": station_name,
                "file": str(file_path.relative_to(BASE_DIR)),
                "rows": len(df),
                "unique_dates": unique_dates,
                "expected_days_in_year": expected_days,
                "coverage_pct": round((unique_dates / expected_days) * 100, 2),
                "start_date": valid_ts.min().strftime("%Y-%m-%d") if not valid_ts.empty else None,
                "end_date": valid_ts.max().strftime("%Y-%m-%d") if not valid_ts.empty else None,
                "invalid_timestamps": int(timestamps.isna().sum()),
                "duplicate_timestamps": int(timestamps.duplicated().sum()),
                "negative_values": negative_count,
            }

            for pollutant in KEY_POLLUTANTS:
                short_name = pollutant.split(" ")[0]
                if pollutant in df.columns:
                    report_entry[f"missing_{short_name}"] = int(df[pollutant].isna().sum())
                else:
                    report_entry[f"missing_{short_name}"] = None

            all_data.append(df)
            report_rows.append(report_entry)

        except Exception as exc:
            failed_files.append(f"{file_path}: {exc}")

    # ========================================================
    # 3. CONSOLIDATE DATASET (NO IMPUTATION / NO DELETION)
    # ========================================================
    if all_data:
        consolidated = pd.concat(all_data, ignore_index=True)
        consolidated["_sort_ts"] = pd.to_datetime(consolidated["timestamp"], errors="coerce")
        consolidated = (
            consolidated.sort_values(["station_id", "_sort_ts"], kind="mergesort")
            .drop(columns=["_sort_ts"])
            .reset_index(drop=True)
        )
        cross_file_dups = int(
            consolidated.duplicated(subset=["station_id", "date"], keep=False).sum()
        )
        print(f"Cross-file duplicate (station_id, date) rows: {cross_file_dups}")
        consolidated.to_csv(CONSOLIDATED_FILE, index=False)

    # ========================================================
    # 4. SAVE VALIDATION REPORT
    # ========================================================
    if report_rows:
        report = pd.DataFrame(report_rows)
        report.to_csv(
            REPORT_FILE,
            index=False,
        )

    # ========================================================
    # 5. FINAL SUMMARY
    # ========================================================
    print("\n" + "=" * 75)
    print("PIPELINE SUMMARY")
    print("=" * 75)
    print("Files discovered:", total_files)
    print("Files processed:", len(all_data))
    print("Files failed:", len(failed_files))

    if all_data:
        print(
            "Total consolidated records:",
            len(consolidated),
        )
        print(
            "Unique stations:",
            consolidated["station_id"].nunique(),
        )
        print(
            "Consolidated dataset:",
            CONSOLIDATED_FILE,
        )
        print(
            "Validation report:",
            REPORT_FILE,
        )

    if failed_files:
        print("\nFAILED FILES:")
        for failure in failed_files:
            print(failure)

    print("\nPipeline execution completed.")


if __name__ == "__main__":
    main()
