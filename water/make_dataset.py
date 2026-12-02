"""
Step 2: Turn daily weather into a labelled weekly dataset of IRRIGATION NEED (Low / Medium / High).

How the label is made (rule-derived, not measured on farms):
  1. ET0  = reference evapotranspiration, FAO-56 Penman-Monteith (Allen et al. 1998, eq. 6)
  2. ETc  = Kc x ET0, the crop's water need; Kc from FAO-56 Table 12 for each crop stage
  3. Peff = 80% of the rain (CROPWAT "fixed percentage" effective-rain option)
  4. rain_cover = Peff / ETc  (how much of the crop's need the rain met that week)
     rain_cover >= 0.75 -> Low,  0.25-0.75 -> Medium,  < 0.25 -> High irrigation need
  5. 10% of labels are changed at random (like real-world mistakes).
Output: data/water_data.csv
Run: python make_dataset.py
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
STAGES = ["initial", "development", "mid_season", "late_season"]

# FAO-56 Table 12 crop coefficients (Kc_ini, Kc_mid, Kc_end). "development" = average of ini and mid.
# Season length (weeks) and sowing week: typical Karnataka crops (UAS Bengaluru package of practices).
CROPS = {
    "rice":      {"kc": (1.05, 1.20, 0.75), "weeks": 17, "sow_week": 26},   # ~120 days, kharif
    "maize":     {"kc": (0.30, 1.20, 0.50), "weeks": 16, "sow_week": 25},   # ~110 days, kharif
    "ragi":      {"kc": (0.30, 1.00, 0.30), "weeks": 16, "sow_week": 29},   # finger millet ("millet" in FAO-56)
    "cotton":    {"kc": (0.35, 1.15, 0.60), "weeks": 24, "sow_week": 25},   # ~165 days
    "sugarcane": {"kc": (0.40, 1.25, 0.75), "weeks": 52, "sow_week": 2},    # 12-month crop
}
STAGE_SHARE = [0.15, 0.25, 0.40, 0.20]   # share of the season in each stage (FAO-56 ch. 6 style)
EFFECTIVE_RAIN = 0.8                      # CROPWAT fixed-percentage method
LOW_CUT, HIGH_CUT = 0.75, 0.25            # rain_cover cut-offs for Low / High
NOISE = 0.10


def sat_vp(t):
    """Saturation vapour pressure (kPa) at air temperature t (deg C). FAO-56 eq. 11."""
    return 0.6108 * np.exp(17.27 * t / (t + 237.3))


def et0_fao56(tmax, tmin, rh, wind, rs, lat, elevation, day_of_year):
    """Daily reference evapotranspiration ET0 (mm/day), FAO-56 Penman-Monteith (eq. 6).
    Works on single numbers or on whole pandas columns."""
    t = (tmax + tmin) / 2
    pressure = 101.3 * ((293 - 0.0065 * elevation) / 293) ** 5.26          # eq. 7
    gamma = 0.000665 * pressure                                              # eq. 8
    es = (sat_vp(tmax) + sat_vp(tmin)) / 2                                   # eq. 12
    ea = rh / 100 * es                                                       # eq. 19 (mean RH)
    delta = 4098 * sat_vp(t) / (t + 237.3) ** 2                              # eq. 13
    # Sun energy at the top of the atmosphere (eq. 21-25)
    phi = np.radians(lat)
    dr = 1 + 0.033 * np.cos(2 * np.pi * day_of_year / 365)
    dec = 0.409 * np.sin(2 * np.pi * day_of_year / 365 - 1.39)
    ws = np.arccos(-np.tan(phi) * np.tan(dec))
    ra = 24 * 60 / np.pi * 0.0820 * dr * (ws * np.sin(phi) * np.sin(dec) + np.cos(phi) * np.cos(dec) * np.sin(ws))
    rso = (0.75 + 2e-5 * elevation) * ra                                     # eq. 37
    rns = 0.77 * rs                                                          # eq. 38
    rnl = 4.903e-9 * ((tmax + 273.16) ** 4 + (tmin + 273.16) ** 4) / 2 \
        * (0.34 - 0.14 * np.sqrt(ea)) * (1.35 * np.minimum(rs / rso, 1) - 0.35)  # eq. 39
    rn = rns - rnl
    return (0.408 * delta * rn + gamma * 900 / (t + 273) * wind * (es - ea)) / \
           (delta + gamma * (1 + 0.34 * wind))


def stage_and_kc(crop, week_in_season):
    """Crop stage name and its Kc for week number i (0 = sowing week)."""
    kc_ini, kc_mid, kc_end = CROPS[crop]["kc"]
    kcs = [kc_ini, (kc_ini + kc_mid) / 2, kc_mid, kc_end]
    share = week_in_season / CROPS[crop]["weeks"]
    total = 0
    for stage, part, kc in zip(STAGES, STAGE_SHARE, kcs):
        total += part
        if share < total:
            return stage, kc
    return STAGES[-1], kcs[-1]


def need_class(rain_cover):
    if rain_cover >= LOW_CUT:
        return "Low"
    if rain_cover >= HIGH_CUT:
        return "Medium"
    return "High"


DAY_COLS = ["T2M_MAX", "T2M_MIN", "RH2M", "WS2M", "ALLSKY_SFC_SW_DWN", "PRECTOTCORR", "et0", "vpd"]


def add_daily_features(daily):
    """Add daily ET0 and VPD (engineered features) and the week number 1-52.
    Day 365 (and 366) is dropped so that every week has exactly 7 days."""
    daily = daily.copy()
    daily["date"] = pd.to_datetime(daily["date"])
    daily = daily[daily["date"].dt.day_of_year <= 364]
    daily["et0"] = et0_fao56(daily["T2M_MAX"], daily["T2M_MIN"], daily["RH2M"], daily["WS2M"],
                             daily["ALLSKY_SFC_SW_DWN"], daily["lat"], daily["elevation_m"],
                             daily["date"].dt.day_of_year)
    daily["vpd"] = sat_vp((daily["T2M_MAX"] + daily["T2M_MIN"]) / 2) * (1 - daily["RH2M"] / 100)
    daily["dry_day"] = (daily["PRECTOTCORR"] < 1).astype(int)
    daily["year"] = daily["date"].dt.year
    daily["week"] = (daily["date"].dt.day_of_year - 1) // 7 + 1
    return daily


def weekly_weather(daily):
    """Daily rows (with add_daily_features) -> one row per district, year and week."""
    weekly = daily.groupby(["district", "year", "week"]).agg(
        tmax=("T2M_MAX", "mean"), tmin=("T2M_MIN", "mean"), humidity=("RH2M", "mean"),
        wind=("WS2M", "mean"), radiation=("ALLSKY_SFC_SW_DWN", "mean"),
        rain_mm=("PRECTOTCORR", "sum"), et0_mm=("et0", "sum"), vpd_kpa=("vpd", "mean"),
        dry_days=("dry_day", "sum")).reset_index()
    weekly["rain_prev_week"] = weekly.groupby("district")["rain_mm"].shift(1)
    return weekly.round(2)


def day_sequences(daily, rows):
    """The LSTM input: for every row (district, year, week) the 14 daily values of the previous
    week + this week, with the 8 DAY_COLS each -> array of shape (rows, 14, 8)."""
    weeks = {key: part[DAY_COLS].to_numpy(dtype="float32")
             for key, part in daily.groupby(["district", "year", "week"])}
    out = []
    for district, year, week in zip(rows["district"], rows["year"], rows["week"]):
        before = (district, year, week - 1) if week > 1 else (district, year - 1, 52)
        out.append(np.vstack([weeks[before], weeks[(district, year, week)]]))
    return np.stack(out)


if __name__ == "__main__":
    daily = add_daily_features(pd.read_csv(os.path.join(HERE, "data", "weather_daily.csv")))
    weekly = weekly_weather(daily)
    by_key = weekly.set_index(["district", "year", "week"])

    rows = []
    for (district, year), _ in weekly.groupby(["district", "year"]):
        for crop, info in CROPS.items():
            for i in range(info["weeks"]):
                week = (info["sow_week"] + i - 1) % 52 + 1
                if (district, year, week) not in by_key.index:
                    continue
                w = by_key.loc[(district, year, week)]
                stage, kc = stage_and_kc(crop, i)
                etc = kc * w["et0_mm"]
                rain_cover = min(1.0, EFFECTIVE_RAIN * w["rain_mm"] / etc)
                rows.append({"district": district, "year": year, "week": week, "crop": crop,
                             "crop_stage": stage, **w.to_dict(), "kc": kc, "etc_mm": round(etc, 2),
                             "net_need_mm": round(max(0.0, etc - EFFECTIVE_RAIN * w["rain_mm"]), 2),
                             "rule_label": need_class(rain_cover)})
    data = pd.DataFrame(rows).dropna(subset=["rain_prev_week"])

    # 10% label noise: pick rows at random and give them a different class
    rng = np.random.default_rng(42)
    data["irrigation_need"] = data["rule_label"]
    noisy = rng.random(len(data)) < NOISE
    data.loc[noisy, "irrigation_need"] = [rng.choice([c for c in ["Low", "Medium", "High"] if c != lab])
                                          for lab in data.loc[noisy, "rule_label"]]
    data.to_csv(os.path.join(HERE, "data", "water_data.csv"), index=False)
    print(len(data), "rows saved")
    print(data["irrigation_need"].value_counts().to_string())
    print(pd.crosstab(data["crop"], data["rule_label"]).to_string())
    print("mean weekly ET0 (mm):", round(data["et0_mm"].mean(), 1))
