
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = BASE_DIR / "raw" / "cpcb_national_historical.csv"
OUTPUT_FILE = BASE_DIR / "processed" / "cpcb_ghaziabad_historical.csv"

df = pd.read_csv(INPUT_FILE)

# Extract Ghaziabad records.
ghaziabad = df[
    (df["State/UT"].str.strip().str.lower() == "uttar pradesh")
    & (df["City"].str.strip().str.lower() == "ghaziabad")
].copy()

# Convert month names into numbers.
month_numbers = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
    "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
    "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}

ghaziabad["month_number"] = (
    ghaziabad["Month"].str.strip().map(month_numbers)
)

# Construct the date when the monthly maximum was observed.
ghaziabad["observation_date"] = pd.to_datetime({
    "year": ghaziabad["Year"],
    "month": ghaziabad["month_number"],
    "day": ghaziabad[
        "Day of Month on which Highest AQI Observed"
    ],
}, errors="coerce")

# Standardize column names and document the data's meaning.
ghaziabad = ghaziabad.rename(columns={
    "Maximum AQI value": "maximum_aqi"
})

ghaziabad["geographic_resolution"] = "city"
ghaziabad["measurement_type"] = "monthly_maximum_aqi"
ghaziabad["source"] = "CPCB historical CSV"

# Keep only the useful standardized columns.
output_columns = [
    "City",
    "observation_date",
    "maximum_aqi",
    "geographic_resolution",
    "measurement_type",
    "source",
]

result = ghaziabad[output_columns].copy()

# Save without changing the original national dataset.
result.to_csv(OUTPUT_FILE, index=False)

print("========== CLEAN GHAZIABAD AQI HISTORY ==========")
print("Records:", len(result))
print("Columns:", result.columns.tolist())
print("Missing AQI:", result["maximum_aqi"].isna().sum())
print("Missing dates:", result["observation_date"].isna().sum())
print("Earliest observation:", result["observation_date"].min())
print("Latest observation:", result["observation_date"].max())
print("Saved to:", OUTPUT_FILE)

assert len(result) == 16
assert result["maximum_aqi"].notna().all()
assert result["observation_date"].notna().all()

print("Verification: PASSED")
