"""
Step 5: Use the trained CNN (models/best_model.onnx, run with onnxruntime - no PyTorch needed)
to predict CLIMATE STRESS from the daily rain and max temperature of a month: either the latest
30 days for a district (NASA POWER) or any past month from our 1991-2024 data.
Used by app.py, the integrated app and the MCP server.

Run: python predict.py   (prints examples)
"""
import json
import os
from datetime import date, timedelta
import numpy as np
import onnxruntime as ort
import pandas as pd
from fetch_data import DISTRICTS, fetch_daily
from make_dataset import CROPS, RAINY_DAY_MM, day_channels, longest_dry_spell, static_values

HERE = os.path.dirname(os.path.abspath(__file__))
SESSION = ort.InferenceSession(os.path.join(HERE, "models", "best_model.onnx"))
CLASSES = json.load(open(os.path.join(HERE, "models", "preprocess.json")))["classes"]
NORMALS = pd.read_csv(os.path.join(HERE, "data", "normals_1991_2020.csv")).set_index(["district", "month"])
PAST = pd.read_csv(os.path.join(HERE, "data", "weather_daily.csv"), parse_dates=["date"])


def normals(district, month):
    """1991-2020 normal rain (mm) and normal mean max temperature (deg C) for a district and month."""
    row = NORMALS.loc[(district, month)]
    return {"normal_rain_mm": round(float(row["normal_rain_mm"]), 1), "normal_tmax": round(float(row["normal_tmax"]), 1)}


def climate_stress(crop, district, month, rain, tmax):
    """rain, tmax = lists of daily rain (mm) and max temperature (deg C) for up to 31 days.
    Returns (label, confidence, {class: probability}, summary numbers of the month)."""
    normal = normals(district, month)
    days = day_channels(rain, tmax, normal["normal_rain_mm"], CROPS[crop]["heat_c"])[None]
    static = np.array([static_values(crop, normal["normal_rain_mm"])], dtype="float32")
    scores = SESSION.run(None, {"days": days, "static": static})[0][0]
    probs = np.exp(scores - scores.max()) / np.exp(scores - scores.max()).sum()   # softmax
    best = int(probs.argmax())
    rain, tmax = np.asarray(rain, dtype=float), np.asarray(tmax, dtype=float)
    summary = {"rain_mm": round(float(rain.sum()), 1), **normal,
               "rain_dev_pct": round(100 * (rain.sum() - normal["normal_rain_mm"]) / max(normal["normal_rain_mm"], 0.1)),
               "max_dry_spell": longest_dry_spell(rain), "rainy_days": int((rain >= RAINY_DAY_MM).sum()),
               "heat_days": int((tmax >= CROPS[crop]["heat_c"]).sum()), "tmax_mean": round(float(tmax.mean()), 1)}
    return CLASSES[best], float(probs[best]), {c: round(float(p), 3) for c, p in zip(CLASSES, probs)}, summary


def past_month(district, year, month):
    """Daily rows of one month from our saved 1991-2024 data."""
    d = PAST[(PAST["district"] == district) & (PAST["date"].dt.year == year) & (PAST["date"].dt.month == month)]
    return d[["date", "PRECTOTCORR", "T2M_MAX"]].reset_index(drop=True)


def latest_days(district):
    """The latest 30 days NASA POWER has (data arrive a few days late)."""
    lat, lon = DISTRICTS[district]
    today = date.today()
    daily = fetch_daily(lat, lon, (today - timedelta(days=45)).strftime("%Y%m%d"),
                        today.strftime("%Y%m%d")).dropna().tail(30)
    return daily[["PRECTOTCORR", "T2M_MAX"]].rename_axis("date").reset_index()


if __name__ == "__main__":
    july = past_month("Raichur", 2023, 7)
    print("Raichur, rice, July 2023:", climate_stress("rice", "Raichur", 7, july["PRECTOTCORR"], july["T2M_MAX"]))
    live = latest_days("Mandya")
    month = int(live["date"].iloc[-1].month)
    print("Latest 30 days, Mandya:", climate_stress("sugarcane", "Mandya", month, live["PRECTOTCORR"], live["T2M_MAX"]))
