"""
Step 1: Download REAL daily weather for 9 Karnataka districts from NASA POWER (free, no API key).

We need everything the FAO-56 Penman-Monteith formula uses to compute crop water need:
  T2M_MAX, T2M_MIN  : daily max / min air temperature (deg C)
  RH2M              : relative humidity (%)
  WS2M              : wind speed at 2 m (m/s)
  ALLSKY_SFC_SW_DWN : sunshine energy reaching the ground (MJ/m2/day)
  PRECTOTCORR       : rainfall (mm/day)
Output: data/weather_daily.csv (2015-2024, one row per district per day)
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
PARAMS = "T2M_MAX,T2M_MIN,RH2M,WS2M,ALLSKY_SFC_SW_DWN,PRECTOTCORR"
URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def fetch_daily(lat, lon, start, end):
    """Daily weather table (index = date) plus the elevation (m) of the NASA grid cell."""
    reply = requests.get(URL, params={"parameters": PARAMS, "community": "AG", "latitude": lat,
                                      "longitude": lon, "start": start, "end": end,
                                      "format": "JSON"}, timeout=120)
    data = reply.json()
    daily = pd.DataFrame(data["properties"]["parameter"])
    daily.index = pd.to_datetime(daily.index, format="%Y%m%d")
    daily = daily.replace(-999, float("nan"))          # NASA POWER uses -999 for missing
    elevation = data["geometry"]["coordinates"][2]
    return daily, elevation


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    tables = []
    for district, (lat, lon) in DISTRICTS.items():
        daily, elevation = fetch_daily(lat, lon, "20150101", "20241231")
        daily.insert(0, "district", district)
        daily.insert(1, "lat", lat)
        daily.insert(2, "elevation_m", elevation)
        tables.append(daily.rename_axis("date").reset_index())
        print(district, len(daily), "days, elevation", elevation, "m")
    out = pd.concat(tables)
    out.to_csv(os.path.join(HERE, "data", "weather_daily.csv"), index=False)
    print("Saved", len(out), "rows")
