"""
Step 2: Turn 34 years of daily weather into a labelled MONTHLY dataset of CLIMATE STRESS
(Low / Medium / High) for each crop, district and month the crop is in the field.

Features we engineer (per district, month, year):
  rain_dev_pct  : % rain above/below the 1991-2020 normal of that district and month
  max_dry_spell : longest run of days with < 2.5 mm rain (IMD: a "rainy day" has >= 2.5 mm)
  heat_days     : days with max temperature >= the crop's critical temperature
  tmax_anomaly  : mean max temperature minus its 1991-2020 normal (deg C)

Stress points (rule-derived, thresholds cited in data/DATA_DICTIONARY.md):
  rain deficient (dev <= -20%, IMD)                 +1   (large deficient <= -60%: +2)
  rain large excess (dev >= +60%, IMD)              +1
  dry spell >= 14 days (CRIDA: 2-week dry spell)    +1
  heat days >= 5                                    +1   (>= 10: +2)
  Rain and dry-spell points only count in months whose normal rain is >= 50 mm
  (in the dry season small numbers make the % deviation meaningless).
Label: 0 points -> Low, 1 point -> Medium, 2 or more -> High. Then 10% random label noise.
Output: data/climate_data.csv
Run: python make_dataset.py
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAINY_DAY_MM = 2.5
WET_MONTH_MM = 50
NOISE = 0.10

# Months in the field (Karnataka kharif season; sugarcane is a 12-month crop) and the daily
# maximum temperature above which the crop suffers heat stress.
CROPS = {
    "rice":      {"months": [6, 7, 8, 9, 10], "heat_c": 35},          # >35 C at flowering -> sterile grains (review, PMC9834771)
    "maize":     {"months": [6, 7, 8, 9, 10], "heat_c": 35},          # >35 C at flowering (CIMMYT review, PMC7885763)
    "ragi":      {"months": [7, 8, 9, 10, 11], "heat_c": 35},         # FAO ECOCROP absolute max 35 C
    "cotton":    {"months": [6, 7, 8, 9, 10, 11], "heat_c": 42},      # FAO ECOCROP absolute max 42 C
    "sugarcane": {"months": list(range(1, 13)), "heat_c": 41},        # FAO ECOCROP absolute max 41 C
}


def longest_dry_spell(rain):
    """Longest run of consecutive days with rain < 2.5 mm."""
    longest = run = 0
    for r in rain:
        run = run + 1 if r < RAINY_DAY_MM else 0
        longest = max(longest, run)
    return longest


def stress_points(dev, dry_spell, heat_days, normal_rain):
    points = 0
    if normal_rain >= WET_MONTH_MM:
        if dev <= -60:
            points += 2
        elif dev <= -20:
            points += 1
        elif dev >= 60:
            points += 1
        if dry_spell >= 14:
            points += 1
    if heat_days >= 10:
        points += 2
    elif heat_days >= 5:
        points += 1
    return points


def stress_class(points):
    return "Low" if points == 0 else "Medium" if points == 1 else "High"


def monthly_table(daily):
    """Daily rows -> one row per district, year, month with rain, Tmax and dry spell."""
    daily = daily.copy()
    daily["date"] = pd.to_datetime(daily["date"])
    daily["year"], daily["month"] = daily["date"].dt.year, daily["date"].dt.month
    groups = daily.groupby(["district", "year", "month"])
    monthly = groups.agg(rain_mm=("PRECTOTCORR", "sum"), tmax_mean=("T2M_MAX", "mean"),
                         rainy_days=("PRECTOTCORR", lambda r: int((r >= RAINY_DAY_MM).sum())))
    monthly["max_dry_spell"] = groups["PRECTOTCORR"].apply(longest_dry_spell)
    return monthly.reset_index(), daily


def add_normals(monthly):
    """Add the 1991-2020 normal rain and Tmax for each district and month, and the deviations."""
    base = monthly[monthly["year"].between(1991, 2020)]
    normals = base.groupby(["district", "month"]).agg(normal_rain_mm=("rain_mm", "mean"),
                                                      normal_tmax=("tmax_mean", "mean")).reset_index()
    monthly = monthly.merge(normals, on=["district", "month"])
    monthly["rain_dev_pct"] = 100 * (monthly["rain_mm"] - monthly["normal_rain_mm"]) / monthly["normal_rain_mm"]
    monthly["tmax_anomaly"] = monthly["tmax_mean"] - monthly["normal_tmax"]
    return monthly


N_DAYS = 31   # every month is padded to 31 days for the CNN


def day_channels(rain, tmax, normal_rain, heat_c):
    """The CNN input for one crop-month: 31 days x 4 daily values (missing days stay 0).
      0: rain that day / normal rain of the whole month (capped at 1)  -> the sum is the rain ratio
      1: (max temperature - the crop's heat limit) / 5                  -> above 0 = a hot day
      2: dry-day counter: days in a row with < 2.5 mm, / 14             -> 1.0 = a 14-day dry spell
      3: 1 for a real day, 0 for padding"""
    rain, tmax = np.asarray(rain, dtype=float)[:N_DAYS], np.asarray(tmax, dtype=float)[:N_DAYS]
    counter, run = [], 0
    for r in rain:
        run = run + 1 if r < RAINY_DAY_MM else 0
        counter.append(run)
    out = np.zeros((N_DAYS, 4), dtype="float32")
    out[:len(rain), 0] = np.minimum(rain / max(normal_rain, 1.0), 1.0)
    out[:len(rain), 1] = (tmax - heat_c) / 5
    out[:len(rain), 2] = np.array(counter) / 14
    out[:len(rain), 3] = 1.0
    return out


def static_values(crop, normal_rain):
    """Crop as 0/1 columns + normal rain (/100 mm) + wet-month flag (normal rain >= 50 mm)."""
    return [1.0 if crop == c else 0.0 for c in CROPS] + [normal_rain / 100, float(normal_rain >= WET_MONTH_MM)]


def month_sequences(daily, rows):
    """CNN inputs for every row (crop, district, year, month): (rows, 31, 4) and (rows, 7)."""
    months = {key: part for key, part in daily.groupby(["district", "year", "month"])}
    days, static = [], []
    for r in rows.itertuples():
        part = months[(r.district, r.year, r.month)]
        days.append(day_channels(part["PRECTOTCORR"], part["T2M_MAX"], r.normal_rain_mm, CROPS[r.crop]["heat_c"]))
        static.append(static_values(r.crop, r.normal_rain_mm))
    return np.stack(days), np.array(static, dtype="float32")


if __name__ == "__main__":
    raw = pd.read_csv(os.path.join(HERE, "data", "weather_daily.csv"))
    monthly, daily = monthly_table(raw)
    monthly = add_normals(monthly)
    # Normals are also saved: the app compares live weather against them
    monthly.groupby(["district", "month"])[["normal_rain_mm", "normal_tmax"]].first().round(2) \
        .to_csv(os.path.join(HERE, "data", "normals_1991_2020.csv"))

    rows = []
    for crop, info in CROPS.items():
        hot = daily.assign(hot=daily["T2M_MAX"] >= info["heat_c"]) \
                   .groupby(["district", "year", "month"])["hot"].sum().rename("heat_days")
        part = monthly[monthly["month"].isin(info["months"])].merge(hot.reset_index(),
                                                                    on=["district", "year", "month"])
        part.insert(0, "crop", crop)
        rows.append(part)
    data = pd.concat(rows, ignore_index=True)
    data["stress_points"] = [stress_points(d, s, h, n) for d, s, h, n in
                             zip(data["rain_dev_pct"], data["max_dry_spell"], data["heat_days"], data["normal_rain_mm"])]
    data["rule_label"] = data["stress_points"].map(stress_class)

    rng = np.random.default_rng(42)
    data["climate_stress"] = data["rule_label"]
    noisy = rng.random(len(data)) < NOISE
    data.loc[noisy, "climate_stress"] = [rng.choice([c for c in ["Low", "Medium", "High"] if c != lab])
                                         for lab in data.loc[noisy, "rule_label"]]
    data = data.round(2)
    data.to_csv(os.path.join(HERE, "data", "climate_data.csv"), index=False)
    print(len(data), "rows saved")
    print(data["climate_stress"].value_counts().to_string())
    print(pd.crosstab(data["crop"], data["rule_label"]).to_string())
