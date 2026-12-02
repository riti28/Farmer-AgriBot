"""
Step 2: Combine REAL soil (SoilGrids) and REAL yearly weather (NASA POWER) and label each
soil point x crop x year with a CROP SUITABILITY class: Suitable / Moderately suitable / Not suitable.

Label rule (rule-derived from FAO ECOCROP crop requirements, see data/DATA_DICTIONARY.md):
  For 4 factors - soil pH, soil texture, yearly rainfall, mean temperature - give
     2 points if inside the crop's OPTIMAL range,
     1 point  if outside optimal but inside the ABSOLUTE range,
     0 points if outside the absolute range.
  Any factor with 0 -> Not suitable;  all factors 2 -> Suitable;  otherwise -> Moderately suitable.
  Rainfall is rainfed rainfall: irrigation is not counted.
  Then 10% of labels are changed at random (like real-world mistakes).

Engineered features: texture_class (light/medium/heavy), c_to_n (organic carbon / nitrogen),
aridity_index (De Martonne: rain / (temperature + 10)).
Output: data/soil_data.csv
Run: python make_dataset.py
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
NOISE = 0.10
CLASSES = ["Suitable", "Moderately suitable", "Not suitable"]

# FAO ECOCROP values (optimal min, optimal max, absolute min, absolute max).
# texture: (optimal textures, allowed textures); "any" = ECOCROP gives no limit or "wide".
ECOCROP = {
    "rice":      {"temp": (20, 30, 10, 36), "rain": (1500, 2000, 1000, 4000), "ph": (5.5, 7.0, 4.5, 9.0),
                  "texture": ("any", "any")},                                          # Oryza sativa
    "maize":     {"temp": (18, 33, 10, 47), "rain": (600, 1200, 400, 1800), "ph": (5.0, 7.0, 4.5, 8.5),
                  "texture": ("any", "any")},                                          # Zea mays
    "ragi":      {"temp": (18, 30, 8, 35), "rain": (500, 1100, 300, 4300), "ph": (6.0, 7.0, 5.5, 8.2),
                  "texture": (("medium",), ("heavy", "medium", "light"))},             # Eleusine coracana
    "cotton":    {"temp": (22, 36, 15, 42), "rain": (750, 1200, 450, 1500), "ph": (6.0, 7.5, 5.0, 9.5),
                  "texture": (("heavy", "medium"), ("heavy", "medium", "light"))},     # Gossypium hirsutum
    "sugarcane": {"temp": (24, 37, 15, 41), "rain": (1500, 2000, 1000, 5000), "ph": (5.0, 8.0, 4.5, 9.0),
                  "texture": ("any", "any")},                                          # Saccharum officinarum
}


def texture_class(sand, clay):
    """Simple ECOCROP-style texture group from the % of sand and clay (USDA texture triangle, simplified)."""
    if clay >= 40:
        return "heavy"
    if sand >= 70:
        return "light"
    return "medium"


def range_points(value, ranges):
    opt_min, opt_max, abs_min, abs_max = ranges
    if opt_min <= value <= opt_max:
        return 2
    if abs_min <= value <= abs_max:
        return 1
    return 0


def texture_points(texture, allowed):
    optimal, possible = allowed
    if optimal == "any" or texture in optimal:
        return 2
    return 1 if possible == "any" or texture in possible else 0


def suitability(crop, ph, texture, rain_mm, temp_c):
    need = ECOCROP[crop]
    points = [range_points(ph, need["ph"]), texture_points(texture, need["texture"]),
              range_points(rain_mm, need["rain"]), range_points(temp_c, need["temp"])]
    if 0 in points:
        return "Not suitable"
    return "Suitable" if min(points) == 2 else "Moderately suitable"


def add_features(table):
    """Engineered features (used here and in predict.py)."""
    table["texture_class"] = [texture_class(s, c) for s, c in zip(table["sand"], table["clay"])]
    table["c_to_n"] = (table["soc"] / table["nitrogen"]).round(2)
    table["aridity_index"] = (table["rain_mm"] / (table["temp_c"] + 10)).round(2)
    return table


if __name__ == "__main__":
    soil = pd.read_csv(os.path.join(HERE, "data", "soil_raw.csv"))
    weather = pd.read_csv(os.path.join(HERE, "data", "weather_yearly.csv"))
    data = soil.merge(weather, on="district")                      # every soil point x every year
    data = data.merge(pd.DataFrame({"crop": list(ECOCROP)}), how="cross")
    data = add_features(data)
    data["rule_label"] = [suitability(*r) for r in
                          zip(data["crop"], data["phh2o"], data["texture_class"], data["rain_mm"], data["temp_c"])]

    rng = np.random.default_rng(42)
    data["suitability"] = data["rule_label"]
    noisy = rng.random(len(data)) < NOISE
    data.loc[noisy, "suitability"] = [rng.choice([c for c in CLASSES if c != lab])
                                      for lab in data.loc[noisy, "rule_label"]]
    data.to_csv(os.path.join(HERE, "data", "soil_data.csv"), index=False)
    print(len(data), "rows saved")
    print(data["suitability"].value_counts().to_string())
    print(pd.crosstab(data["crop"], data["rule_label"]).to_string())
    print(data["texture_class"].value_counts().to_string())
