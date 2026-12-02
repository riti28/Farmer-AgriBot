"""
Step 5: Use the trained model to predict IRRIGATION NEED for one crop-week,
and load the latest real week of weather for a district from NASA POWER.
Used by app.py, the integrated app and the MCP server.

Run: python predict.py   (prints one example)
"""
import os
from datetime import date, timedelta
import joblib
import pandas as pd
from fetch_data import DISTRICTS, fetch_daily
from make_dataset import CROPS, EFFECTIVE_RAIN, STAGES, et0_fao56, sat_vp

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = joblib.load(os.path.join(HERE, "models", "best_model.joblib"))
ELEVATION = {"Mandya": 790, "Mysuru": 788, "Raichur": 425, "Dharwad": 628, "Belagavi": 642,   # m, from NASA
             "Hassan": 812, "Shivamogga": 366, "Kalaburagi": 521, "Bengaluru Rural": 842}  # POWER grid


def kc_for(crop, crop_stage):
    """FAO-56 crop coefficient for a crop and stage (development = average of initial and mid)."""
    kc_ini, kc_mid, kc_end = CROPS[crop]["kc"]
    return dict(zip(STAGES, [kc_ini, (kc_ini + kc_mid) / 2, kc_mid, kc_end]))[crop_stage]


def irrigation_need(crop, crop_stage, district, tmax, tmin, humidity, wind, radiation,
                    rain_mm, rain_prev_week, dry_days):
    """Return (label, confidence, {class: probability}, water numbers) for one week.
    Weather values are 7-day means (rain = 7-day totals)."""
    lat = DISTRICTS[district][0]
    day = date.today().timetuple().tm_yday
    et0_week = 7 * float(et0_fao56(tmax, tmin, humidity, wind, radiation, lat, ELEVATION[district], day))
    vpd = float(sat_vp((tmax + tmin) / 2) * (1 - humidity / 100))
    row = pd.DataFrame([{"crop": crop, "crop_stage": crop_stage, "tmax": tmax, "tmin": tmin,
                         "humidity": humidity, "wind": wind, "radiation": radiation, "rain_mm": rain_mm,
                         "rain_prev_week": rain_prev_week, "et0_mm": et0_week, "vpd_kpa": vpd,
                         "dry_days": dry_days}])
    probs = dict(zip(MODEL.classes_, MODEL.predict_proba(row)[0].round(3)))
    best = max(probs, key=probs.get)
    etc = kc_for(crop, crop_stage) * et0_week
    numbers = {"et0_mm": round(et0_week, 1), "etc_mm": round(etc, 1),
               "net_need_mm": round(max(0.0, etc - EFFECTIVE_RAIN * rain_mm), 1)}
    return best, float(probs[best]), {k: float(v) for k, v in probs.items()}, numbers


def latest_weeks(district):
    """Mean weather of the latest 7 days NASA POWER has, plus the rain of the 7 days before."""
    lat, lon = DISTRICTS[district]
    today = date.today()
    daily, _ = fetch_daily(lat, lon, (today - timedelta(days=30)).strftime("%Y%m%d"), today.strftime("%Y%m%d"))
    daily = daily.dropna().tail(14)
    week, before = daily.tail(7), daily.head(7)
    return {"tmax": round(float(week["T2M_MAX"].mean()), 1), "tmin": round(float(week["T2M_MIN"].mean()), 1),
            "humidity": round(float(week["RH2M"].mean()), 1), "wind": round(float(week["WS2M"].mean()), 1),
            "radiation": round(float(week["ALLSKY_SFC_SW_DWN"].mean()), 1),
            "rain_mm": round(float(week["PRECTOTCORR"].sum()), 1),
            "rain_prev_week": round(float(before["PRECTOTCORR"].sum()), 1),
            "dry_days": int((week["PRECTOTCORR"] < 1).sum()),
            "from": week.index[0].date().isoformat(), "to": week.index[-1].date().isoformat()}


if __name__ == "__main__":
    print(irrigation_need("maize", "mid_season", "Raichur", 33, 22, 55, 3, 20, 5, 0, 6))
    w = latest_weeks("Mandya")
    print("Latest week, Mandya:", w)
    print(irrigation_need("rice", "development", "Mandya", **{k: w[k] for k in
          ["tmax", "tmin", "humidity", "wind", "radiation", "rain_mm", "rain_prev_week", "dry_days"]}))
