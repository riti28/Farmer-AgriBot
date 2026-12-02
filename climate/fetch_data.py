"""
Step 1: Download 34 years (1991-2024) of REAL daily weather for 9 Karnataka districts
from NASA POWER (free, no API key). 1991-2020 is the 30-year "normal" (like IMD and WMO use);
we compare each month against that normal.

  T2M_MAX     : daily maximum air temperature (deg C)  -> heat days
  T2M         : daily mean air temperature (deg C)
  PRECTOTCORR : rainfall (mm/day)                       -> rain deviation, dry spells
Output: data/weather_daily.csv
Run: python fetch_data.py
"""
import os
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DISTRICTS = {
    "Mandya": (12.82, 76.76), "Mysuru": (12.12, 76.68), "Raichur": (15.77, 76.76),
    "Dharwad": (15.26, 75.25), "Belagavi": (15.81, 74.86), "Hassan": (13.31, 76.26),
    "Shivamogga": (13.69, 75.24), "Kalaburagi": (17.33, 76.83), "Bengaluru Rural": (13.07, 77.80),
}
URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def fetch_daily(lat, lon, start, end):
    """Daily Tmax, Tmean and rain for one point (index = date)."""
    reply = requests.get(URL, params={"parameters": "T2M_MAX,T2M,PRECTOTCORR", "community": "AG",
                                      "latitude": lat, "longitude": lon, "start": start,
                                      "end": end, "format": "JSON"}, timeout=180)
    daily = pd.DataFrame(reply.json()["properties"]["parameter"])
    daily.index = pd.to_datetime(daily.index, format="%Y%m%d")
    return daily.replace(-999, float("nan"))          # NASA POWER uses -999 for missing


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    tables = []
    for district, (lat, lon) in DISTRICTS.items():
        daily = fetch_daily(lat, lon, "19910101", "20241231")
        daily.insert(0, "district", district)
        tables.append(daily.rename_axis("date").reset_index())
        print(district, len(daily), "days")
    out = pd.concat(tables)
    out.to_csv(os.path.join(HERE, "data", "weather_daily.csv"), index=False)
    print("Saved", len(out), "rows")
