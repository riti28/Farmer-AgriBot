"""
Step 1: Download REAL soil and weather data for 9 Karnataka districts (no API key needed).

  Soil    : ISRIC SoilGrids 2.0 REST API (250 m maps)  -> pH, organic carbon, nitrogen,
            sand, silt, clay, CEC for the top 0-30 cm, at a 3 x 3 grid of points per district
  Weather : NASA POWER daily API -> yearly rainfall and mean temperature, 2015-2024

Outputs: data/soil_raw.csv, data/weather_yearly.csv
Run: python fetch_data.py      (takes ~20 minutes: SoilGrids allows only ~5 calls per minute)
"""
import os
import time
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))

# District points (lat, lon) inside each district; same points as the teammate's zip (checked on a map)
DISTRICTS = {
    "Mandya": (12.82, 76.76), "Mysuru": (12.12, 76.68), "Raichur": (15.77, 76.76),
    "Dharwad": (15.26, 75.25), "Belagavi": (15.81, 74.86), "Hassan": (13.31, 76.26),
    "Shivamogga": (13.69, 75.24), "Kalaburagi": (17.33, 76.83), "Bengaluru Rural": (13.07, 77.80),
}
STEP = 0.08          # grid spacing in degrees (~9 km), so we get 9 soil points per district
SOIL_PROPS = ["phh2o", "soc", "nitrogen", "sand", "silt", "clay", "cec"]
DEPTHS = {"0-5cm": 5, "5-15cm": 10, "15-30cm": 15}   # depth layer -> thickness in cm
# SoilGrids stores whole numbers; divide to get normal units (see the API "d_factor")
DIVIDE = {"phh2o": 10, "soc": 10, "nitrogen": 100, "sand": 10, "silt": 10, "clay": 10, "cec": 10}
SOILGRIDS = "https://rest.isric.org/soilgrids/v2.0/properties/query"
POWER = "https://power.larc.nasa.gov/api/temporal/daily/point"


def soil_at(lat, lon, tries=6, timeout=120):
    """Return {property: depth-weighted mean of 0-30 cm} for one point, or None if no data
    (SoilGrids has no values for towns and water bodies)."""
    params = [("lat", lat), ("lon", lon), ("value", "mean")]
    params += [("property", p) for p in SOIL_PROPS] + [("depth", d) for d in DEPTHS]
    for attempt in range(tries):
        try:
            reply = requests.get(SOILGRIDS, params=params, timeout=timeout)
            if reply.status_code == 200:
                break
        except requests.RequestException:
            pass                             # slow or busy server
        if attempt < tries - 1:
            time.sleep(30)                   # wait and retry
    else:
        raise RuntimeError("SoilGrids did not answer; try again later")
    row = {}
    for layer in reply.json()["properties"]["layers"]:
        values = [d["values"]["mean"] for d in layer["depths"]]
        if None in values:
            return None
        weights = [DEPTHS[d["label"]] for d in layer["depths"]]
        mean = sum(v * w for v, w in zip(values, weights)) / sum(weights)
        row[layer["name"]] = round(mean / DIVIDE[layer["name"]], 2)
    return row


def fetch_daily(lat, lon, start, end):
    """Daily mean temperature (temp, deg C) and rain (mm) between two dates "YYYYMMDD"."""
    reply = requests.get(POWER, params={
        "parameters": "T2M,PRECTOTCORR", "community": "AG", "latitude": lat, "longitude": lon,
        "start": start, "end": end, "format": "JSON"}, timeout=120)
    p = reply.json()["properties"]["parameter"]
    daily = pd.DataFrame({"temp": p["T2M"], "rain": p["PRECTOTCORR"]})
    daily.index = pd.to_datetime(daily.index, format="%Y%m%d")
    return daily.replace(-999, float("nan"))           # NASA POWER uses -999 for missing


def yearly_weather(lat, lon, start_year=2015, end_year=2024):
    """Total rain (mm) and mean temperature (deg C) for each calendar year."""
    daily = fetch_daily(lat, lon, f"{start_year}0101", f"{end_year}1231")
    yearly = daily.groupby(daily.index.year).agg(rain_mm=("rain", "sum"), temp_c=("temp", "mean"))
    return yearly.round(1).rename_axis("year").reset_index()


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)

    weather = []
    for district, (lat, lon) in DISTRICTS.items():
        w = yearly_weather(lat, lon)
        w.insert(0, "district", district)
        weather.append(w)
        print("weather:", district)
    pd.concat(weather).to_csv(os.path.join(HERE, "data", "weather_yearly.csv"), index=False)

    soil = []
    for district, (lat, lon) in DISTRICTS.items():
        for dlat in (-STEP, 0, STEP):
            for dlon in (-STEP, 0, STEP):
                plat, plon = round(lat + dlat, 3), round(lon + dlon, 3)
                row = soil_at(plat, plon)
                print("soil:", district, plat, plon, "no data" if row is None else row)
                if row:
                    soil.append({"district": district, "lat": plat, "lon": plon, **row})
                time.sleep(13)                 # stay under the SoilGrids fair-use limit
    pd.DataFrame(soil).to_csv(os.path.join(HERE, "data", "soil_raw.csv"), index=False)
    print("Saved", len(soil), "soil points")
