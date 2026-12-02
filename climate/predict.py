"""
Step 5: Use the trained model to predict CLIMATE STRESS for one crop-month,
and build the inputs from the latest 30 days of real NASA POWER weather for a district.
Used by app.py, the integrated app and the MCP server.

Run: python predict.py   (prints one example)
"""
import os
from datetime import date, timedelta
import joblib
import pandas as pd
from fetch_data import DISTRICTS, fetch_daily
from make_dataset import CROPS, RAINY_DAY_MM, longest_dry_spell

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = joblib.load(os.path.join(HERE, "models", "best_model.joblib"))
NORMALS = pd.read_csv(os.path.join(HERE, "data", "normals_1991_2020.csv")).set_index(["district", "month"])


def normals(district, month):
    """1991-2020 normal rain (mm) and normal mean max temperature (deg C) for a district and month."""
    row = NORMALS.loc[(district, month)]
    return {"normal_rain_mm": round(float(row["normal_rain_mm"]), 1), "normal_tmax": round(float(row["normal_tmax"]), 1)}


def climate_stress(crop, month, rain_mm, normal_rain_mm, rainy_days, max_dry_spell,
                   tmax_mean, normal_tmax, heat_days):
    """Return (label, confidence, {class: probability}, rain deviation %) for one crop-month."""
    rain_dev = 100 * (rain_mm - normal_rain_mm) / max(normal_rain_mm, 0.1)
    row = pd.DataFrame([{"crop": crop, "month": month, "rain_mm": rain_mm, "normal_rain_mm": normal_rain_mm,
                         "rain_dev_pct": rain_dev, "rainy_days": rainy_days, "max_dry_spell": max_dry_spell,
                         "tmax_mean": tmax_mean, "tmax_anomaly": tmax_mean - normal_tmax,
                         "heat_days": heat_days}])
    probs = dict(zip(MODEL.classes_, MODEL.predict_proba(row)[0].round(3)))
    best = max(probs, key=probs.get)
    return best, float(probs[best]), {k: float(v) for k, v in probs.items()}, round(rain_dev)


def latest_month(district, crop):
    """Inputs from the latest 30 days NASA POWER has (data arrive a few days late)."""
    lat, lon = DISTRICTS[district]
    today = date.today()
    daily = fetch_daily(lat, lon, (today - timedelta(days=45)).strftime("%Y%m%d"),
                        today.strftime("%Y%m%d")).dropna().tail(30)
    month = int(daily.index[-1].month)
    return {"month": month, "rain_mm": round(float(daily["PRECTOTCORR"].sum()), 1),
            "rainy_days": int((daily["PRECTOTCORR"] >= RAINY_DAY_MM).sum()),
            "max_dry_spell": longest_dry_spell(daily["PRECTOTCORR"]),
            "tmax_mean": round(float(daily["T2M_MAX"].mean()), 1),
            "heat_days": int((daily["T2M_MAX"] >= CROPS[crop]["heat_c"]).sum()),
            **normals(district, month),
            "from": daily.index[0].date().isoformat(), "to": daily.index[-1].date().isoformat()}


if __name__ == "__main__":
    print(climate_stress("rice", 7, 40, 150, 6, 16, 30, 29, 0))
    live = latest_month("Raichur", "cotton")
    print("Latest 30 days, Raichur:", live)
    print(climate_stress("cotton", **{k: live[k] for k in ["month", "rain_mm", "normal_rain_mm", "rainy_days",
                                                            "max_dry_spell", "tmax_mean", "normal_tmax", "heat_days"]}))
