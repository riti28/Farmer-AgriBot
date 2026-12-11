"""Rank seasonal crops by estimated stress under manually entered weather."""
from calendar import monthrange
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from make_dataset import CROPS, RAINY_DAY_MM, longest_dry_spell, stress_class, stress_points

DATA = Path(__file__).resolve().parent / "data"
MONTH_KEY = ["district", "year", "month"]
NEIGHBORS = 8


@lru_cache(maxsize=1)
def history():
    """Join the monthly crop records with humidity and their daily weather profiles."""
    crops = pd.read_csv(DATA / "climate_data.csv")
    humidity = pd.read_csv(DATA / "humidity_monthly.csv")
    daily = pd.read_csv(DATA / "weather_daily.csv", parse_dates=["date"]).sort_values("date")
    daily = daily.assign(year=daily.date.dt.year, month=daily.date.dt.month)
    profiles = daily.groupby(MONTH_KEY)
    months = crops.drop_duplicates(MONTH_KEY).drop(
        columns=["crop", "heat_days", "stress_points", "rule_label", "climate_stress"]
    )
    months = months.merge(humidity, on=MONTH_KEY, validate="one_to_one")
    months = months.merge(profiles["T2M"].mean().rename("mean_temp_c"), on=MONTH_KEY,
                          validate="one_to_one")
    return crops, months, profiles


def typical_weather(district, month):
    _, months, _ = history()
    local = months[(months.district == district) & (months.month == month)]
    return local[["mean_temp_c", "tmax_mean", "humidity_pct", "rain_mm"]].median()


def rank_crops(district, month, *, mean_temp_c, mean_high_c, humidity_pct, rain_mm,
               rainy_days=None, dry_spell=None, hot_days=0, hot_high_c=None):
    """Return crops ordered by mean stress points across the closest historical months.

    Compare within the district and calendar month. Shift the daily highs and scale
    the daily rain so the analogs represent the entered scenario before scoring.
    Apply a short hot spell to each analog's warmest days.
    """
    crops, months, profiles = history()
    local = months[(months.district == district) & (months.month == month)]
    if local.empty:
        raise ValueError("Choose a district and month covered by the climate dataset.")

    inputs = {"mean_temp_c": mean_temp_c, "tmax_mean": mean_high_c,
              "humidity_pct": humidity_pct, "rain_mm": rain_mm}
    if not np.isfinite(list(inputs.values())).all():
        raise ValueError("Enter finite values for each weather input.")
    if mean_temp_c > mean_high_c:
        raise ValueError("Average temperature must be at or below the average daily high.")
    if not 0 <= humidity_pct <= 100 or rain_mm < 0:
        raise ValueError("Humidity must be 0–100% and rainfall must be zero or higher.")

    max_days = monthrange(2024, month)[1]
    for days in (rainy_days, dry_spell, hot_days):
        if days is not None and not (0 <= days <= max_days and int(days) == days):
            raise ValueError(f"Enter a whole number of days from 0 to {max_days}.")
    if rainy_days is not None and rainy_days * RAINY_DAY_MM > rain_mm:
        raise ValueError("Total rainfall is too low for the entered number of rainy days.")
    if dry_spell is not None and rain_mm < RAINY_DAY_MM and dry_spell < max_days - (month == 2):
        raise ValueError("With less than 2.5 mm total rainfall, every day counts as dry.")
    if hot_days and (hot_high_c is None or not np.isfinite(hot_high_c) or hot_high_c < mean_high_c):
        raise ValueError("The hot spell high must be at or above the average daily high.")

    required_days = max(rainy_days or 0, dry_spell or 0, hot_days)
    local = local[local.year.map(lambda year: monthrange(year, month)[1]) >= required_days]
    if rainy_days is not None:
        inputs["rainy_days"] = rainy_days
    if dry_spell is not None:
        inputs["max_dry_spell"] = dry_spell
    features = local[list(inputs)]
    # Local variation puts degrees, millimeters, percentages and days on a comparable scale.
    scale = (features.quantile(0.75) - features.quantile(0.25)).clip(lower=1)
    distance = ((features.sub(pd.Series(inputs)).div(scale)) ** 2).mean(axis=1)
    # A zero-rain profile cannot be scaled to a positive monthly total.
    if rain_mm > 0:
        distance = distance[local.rain_mm > 0]
    analogs = local.loc[distance.nsmallest(NEIGHBORS).index]
    if analogs.empty:
        raise ValueError("No comparable historical weather is available.")

    candidates = crops[(crops.district == district) & (crops.month == month)].crop.unique()
    scenarios = []
    for row in analogs.itertuples():
        weather = profiles.get_group((row.district, row.year, row.month))
        highs = weather.T2M_MAX.to_numpy()
        highs = highs + (mean_high_c - highs.mean())
        if hot_days:
            hottest = highs.argsort()[-hot_days:]
            highs[hottest] = np.maximum(highs[hottest], hot_high_c)
        if dry_spell is None:
            rain = weather.PRECTOTCORR.to_numpy()
            rain = rain * (rain_mm / rain.sum()) if rain_mm else np.zeros_like(rain)
            spell = longest_dry_spell(rain)
        else:
            spell = dry_spell
        rain_dev_pct = 100 * (rain_mm - row.normal_rain_mm) / max(row.normal_rain_mm, 0.1)
        scenarios.append((highs, rain_dev_pct, spell, row.normal_rain_mm))

    results = []
    for crop in candidates:
        heat_limit = CROPS[crop]["heat_c"]
        heat_days = [int((highs >= heat_limit).sum()) for highs, _, _, _ in scenarios]
        points = [stress_points(dev, spell, hot, normal)
                  for (_, dev, spell, normal), hot in zip(scenarios, heat_days)]
        results.append({
            "Crop": crop,
            "Mean stress points": round(float(np.mean(points)), 2),
            "Low-stress scenarios": sum(stress_class(p) == "Low" for p in points) / len(points),
            "Mean hot days": round(float(np.mean(heat_days)), 1),
        })
    return pd.DataFrame(results).sort_values(["Mean stress points", "Crop"], ignore_index=True)
