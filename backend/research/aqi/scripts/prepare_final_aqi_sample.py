from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = BASE_DIR / "processed" / "aqi_sample.csv"
OUTPUT_FILE = BASE_DIR / "processed" / "aqi_final_sample.csv"

# Read the existing sample dataset.
df = pd.read_csv(INPUT_FILE)

# Create the standardized dataset.
final_df = pd.DataFrame({
    "station_id": df["station_id"],
    "station_name": df["station"],
    "latitude": df["latitude"],
    "longitude": df["longitude"],
    "timestamp": df["last_update"],
    "PM2.5": df["PM2.5"],
    "PM10": df["PM10"],
    "AQI": pd.NA,
    "source": df["source"],
})

# Save the final dataset.
final_df.to_csv(OUTPUT_FILE, index=False)

# Verification.
print("========== FINAL AQI SAMPLE ==========")
print("Records:", len(final_df))
print("Columns:", final_df.columns.tolist())
print("Missing AQI values:", final_df["AQI"].isna().sum())
print("Saved to:", OUTPUT_FILE)

assert len(final_df) == 9
