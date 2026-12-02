"""
Step 5: Use the trained model to predict CROP SUITABILITY for one field,
and load real soil (SoilGrids) and the last 12 months of weather (NASA POWER) for a district.
Used by app.py, the integrated app and the MCP server.

Run: python predict.py   (prints one example)
"""
import os
from datetime import date, timedelta
import joblib
import pandas as pd
from fetch_data import DISTRICTS, fetch_daily, soil_at
from make_dataset import ECOCROP, add_features

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = joblib.load(os.path.join(HERE, "models", "best_model.joblib"))
SOIL_POINTS = pd.read_csv(os.path.join(HERE, "data", "soil_raw.csv"))   # saved SoilGrids points
SOIL_COLS = ["phh2o", "soc", "nitrogen", "sand", "silt", "clay", "cec"]


def suitability(crop, phh2o, soc, nitrogen, sand, silt, clay, cec, rain_mm, temp_c):
    """Return (label, confidence, {class: probability}) for one crop on one field."""
    row = add_features(pd.DataFrame([{"crop": crop, "phh2o": phh2o, "soc": soc, "nitrogen": nitrogen,
                                      "sand": sand, "silt": silt, "clay": clay, "cec": cec,
                                      "rain_mm": rain_mm, "temp_c": temp_c}]))
    probs = dict(zip(MODEL.classes_, MODEL.predict_proba(row)[0].round(3)))
    best = max(probs, key=probs.get)
    return best, float(probs[best]), {k: float(v) for k, v in probs.items()}


def saved_soil(district):
    """Average of the SoilGrids points we saved for this district (works offline)."""
    return SOIL_POINTS[SOIL_POINTS["district"] == district][SOIL_COLS].mean().round(2).to_dict()


def live_inputs(district):
    """Soil at the district point (SoilGrids, falls back to saved points) + last 12 months of weather."""
    lat, lon = DISTRICTS[district]
    try:
        soil, soil_source = soil_at(lat, lon, tries=1, timeout=30), "SoilGrids (live)"
    except Exception:
        soil = None
    if soil is None:
        soil, soil_source = saved_soil(district), "SoilGrids (saved points for this district)"
    today = date.today()
    daily = fetch_daily(lat, lon, (today - timedelta(days=380)).strftime("%Y%m%d"),
                        today.strftime("%Y%m%d")).dropna().tail(365)
    return {**soil, "rain_mm": round(float(daily["rain"].sum()), 1), "temp_c": round(float(daily["temp"].mean()), 1),
            "soil_source": soil_source, "from": daily.index[0].date().isoformat(),
            "to": daily.index[-1].date().isoformat()}


def all_crops(inputs):
    """Suitability of every crop for the same field: {crop: (label, confidence)}."""
    values = {k: inputs[k] for k in SOIL_COLS + ["rain_mm", "temp_c"]}
    return {crop: suitability(crop, **values)[:2] for crop in ECOCROP}


if __name__ == "__main__":
    print(suitability("ragi", 6.5, 15, 1.5, 55, 15, 30, 20, 750, 24.5))
    live = live_inputs("Raichur")
    print("Live inputs, Raichur:", live)
    print(all_crops(live))
