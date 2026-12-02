"""
Step 5: Use the trained LSTM (models/best_model.onnx, run with onnxruntime - no PyTorch needed)
to predict IRRIGATION NEED from 14 days of daily weather: either the latest real days for a
district (NASA POWER) or any past week from our 2015-2024 data.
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
from make_dataset import CROPS, DAY_COLS, EFFECTIVE_RAIN, STAGES, add_daily_features, et0_fao56, sat_vp

HERE = os.path.dirname(os.path.abspath(__file__))
SESSION = ort.InferenceSession(os.path.join(HERE, "models", "best_model.onnx"))
PREP = json.load(open(os.path.join(HERE, "models", "preprocess.json")))
CLASSES = PREP["classes"]
PAST = add_daily_features(pd.read_csv(os.path.join(HERE, "data", "weather_daily.csv")))
ELEVATION = PAST.groupby("district")["elevation_m"].first().to_dict()   # NASA grid elevation (m)


def kc_for(crop, crop_stage):
    """FAO-56 crop coefficient for a crop and stage (development = average of initial and mid)."""
    kc_ini, kc_mid, kc_end = CROPS[crop]["kc"]
    return dict(zip(STAGES, [kc_ini, (kc_ini + kc_mid) / 2, kc_mid, kc_end]))[crop_stage]


def irrigation_need(crop, crop_stage, days):
    """days = table of 14 daily rows (oldest first) with the DAY_COLS columns.
    Returns (label, confidence, {class: probability}, water numbers for the last 7 days)."""
    x = ((days[DAY_COLS].to_numpy(dtype="float32") - PREP["day_mean"]) / PREP["day_std"]).astype("float32")
    static = np.array([[1.0 if crop == c else 0.0 for c in CROPS] +
                       [1.0 if crop_stage == s else 0.0 for s in STAGES]], dtype="float32")
    scores = SESSION.run(None, {"days": x[None], "static": static})[0][0]
    probs = np.exp(scores - scores.max()) / np.exp(scores - scores.max()).sum()   # softmax
    best = int(probs.argmax())
    week = days.tail(7)
    etc = kc_for(crop, crop_stage) * week["et0"].sum()
    numbers = {"et0_mm": round(float(week["et0"].sum()), 1), "rain_mm": round(float(week["PRECTOTCORR"].sum()), 1),
               "etc_mm": round(float(etc), 1),
               "net_need_mm": round(max(0.0, float(etc - EFFECTIVE_RAIN * week["PRECTOTCORR"].sum())), 1)}
    return CLASSES[best], float(probs[best]), {c: round(float(p), 3) for c, p in zip(CLASSES, probs)}, numbers


def past_days(district, year, week):
    """14 days (week before + the chosen week, 1-52) from our saved 2015-2024 data."""
    d = PAST[PAST["district"] == district]
    before = (year, week - 1) if week > 1 else (year - 1, 52)
    return pd.concat([d[(d["year"] == before[0]) & (d["week"] == before[1])],
                      d[(d["year"] == year) & (d["week"] == week)]])


def latest_days(district):
    """The latest 14 complete days that NASA POWER has (it is a few days behind)."""
    lat, lon = DISTRICTS[district]
    today = date.today()
    daily, _ = fetch_daily(lat, lon, (today - timedelta(days=30)).strftime("%Y%m%d"), today.strftime("%Y%m%d"))
    daily = daily.dropna().tail(14).copy()
    daily["et0"] = et0_fao56(daily["T2M_MAX"], daily["T2M_MIN"], daily["RH2M"], daily["WS2M"],
                             daily["ALLSKY_SFC_SW_DWN"], lat, ELEVATION[district], daily.index.day_of_year)
    daily["vpd"] = sat_vp((daily["T2M_MAX"] + daily["T2M_MIN"]) / 2) * (1 - daily["RH2M"] / 100)
    return daily.rename_axis("date").reset_index()


if __name__ == "__main__":
    print("Raichur, maize at flowering, week 14 of 2019:",
          irrigation_need("maize", "mid_season", past_days("Raichur", 2019, 14))[:3])
    live = latest_days("Mandya")
    print("Latest 14 days, Mandya:", live["date"].iloc[0].date(), "->", live["date"].iloc[-1].date())
    print(irrigation_need("rice", "development", live))
