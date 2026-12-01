from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]

daily = pd.read_csv(
    BASE / "raw/historical/24H/2022/vasundhara.csv",
)
hourly = pd.read_csv(
    BASE / "raw/historical/1H/2022/vasundhara.csv",
)

daily["Timestamp"] = pd.to_datetime(daily["Timestamp"])
hourly["Timestamp"] = pd.to_datetime(hourly["Timestamp"])

daily["Date"] = daily["Timestamp"].dt.date
hourly["Date"] = hourly["Timestamp"].dt.date

for pollutant in ["PM2.5 (µg/m³)", "PM10 (µg/m³)"]:
    hourly_avg = hourly.groupby("Date")[pollutant].agg(
        ["mean", "count"],
    )
    hourly_avg = hourly_avg[hourly_avg["count"] >= 18]

    daily_avg = daily.set_index("Date")[pollutant]

    comparison = pd.concat(
        [
            daily_avg.rename("CPCB_24H"),
            hourly_avg["mean"].rename("Calculated_1H"),
        ],
        axis=1,
    ).dropna()

    comparison["Abs_Diff"] = (
        comparison["CPCB_24H"] - comparison["Calculated_1H"]
    ).abs()

    print(f"\n{'=' * 60}")
    print(f"COMPARING {pollutant}")
    print(f"{'=' * 60}")
    print("Matched days (count >= 18):", len(comparison))
    print("Mean absolute difference:", round(comparison["Abs_Diff"].mean(), 4))
    print("Max absolute difference:", round(comparison["Abs_Diff"].max(), 4))
    print("Correlation:", round(comparison["CPCB_24H"].corr(comparison["Calculated_1H"]), 6))
