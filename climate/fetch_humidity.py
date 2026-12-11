"""Fetch NASA POWER monthly relative humidity for the climate dataset's districts."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

from fetch_data import DISTRICTS

URL = "https://power.larc.nasa.gov/api/temporal/monthly/point"
OUTPUT = Path(__file__).resolve().parent / "data" / "humidity_monthly.csv"


def district_humidity(item):
    district, (lat, lon) = item
    response = requests.get(URL, params={
        "parameters": "RH2M", "community": "AG", "latitude": lat, "longitude": lon,
        "start": 1991, "end": 2024, "format": "JSON",
    }, timeout=90)
    response.raise_for_status()
    monthly = response.json()["properties"]["parameter"]["RH2M"]
    return [
        (district, year, month, monthly[f"{year}{month:02d}"])
        for year in range(1991, 2025) for month in range(1, 13)
    ]


def main():
    with ThreadPoolExecutor(max_workers=4) as executor:
        rows = [row for district_rows in executor.map(district_humidity, DISTRICTS.items())
                for row in district_rows]
    data = pd.DataFrame(rows, columns=["district", "year", "month", "humidity_pct"])
    if not data["humidity_pct"].between(0, 100).all():
        raise ValueError("NASA POWER returned missing or invalid monthly humidity.")
    data.sort_values(["district", "year", "month"]).to_csv(OUTPUT, index=False)


if __name__ == "__main__":
    main()
