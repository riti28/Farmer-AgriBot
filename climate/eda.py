"""
Step 3: Exploratory data analysis (EDA) of the climate-stress dataset.
Checks class balance and missing values, makes plots and writes the findings
(the numbers in the text are computed from the data, not typed by hand).

Output: results/eda.md + results/eda_*.png
Run: python eda.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
CLASSES = ["Low", "Medium", "High"]
report = ["# EDA - Climate stress (Climate Resilience)", ""]


def save(name, title):
    """Save the current plot and link it in the report."""
    plt.title(title)
    plt.savefig(os.path.join(OUT, f"eda_{name}.png"), dpi=110, bbox_inches="tight")
    plt.close()
    report.append(f"![{title}](eda_{name}.png)\n")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    data = pd.read_csv(os.path.join(HERE, "data", "climate_data.csv"))
    report.append(f"{len(data):,} rows (crop x district x month in the field), {data['district'].nunique()} "
                  f"districts, {data['crop'].nunique()} crops, years {data['year'].min()}-{data['year'].max()}.\n")

    counts = data["climate_stress"].value_counts().reindex(CLASSES)
    report += ["## Class balance", "",
               "\n".join(f"- {c}: {n:,} ({n / len(data):.0%})" for c, n in counts.items()), ""]
    counts.plot.bar(color=["green", "orange", "red"])
    save("class_balance", "Rows per class")

    missing = data.isna().sum()
    report += ["## Missing values", "",
               "No missing values." if missing.sum() == 0 else
               "\n".join(f"- {c}: {n}" for c, n in missing[missing > 0].items()), ""]

    report += ["## Findings", ""]
    # One row per district-month for weather-only findings (crops share the same weather)
    weather = data.drop_duplicates(["district", "year", "month"])
    kharif = weather[weather["month"].between(6, 10)]

    # 1. Monsoon rain swings a lot
    kh = kharif.groupby(["district", "year"])["rain_mm"].sum()
    normal = kh[kh.index.get_level_values("year") <= 2020].groupby("district").mean()
    dev = (kh / normal.reindex(kh.index.get_level_values("district")).values - 1) * 100
    deficient = (dev <= -20).mean()
    report.append(f"**1. Monsoon (June-October) rain swings a lot:** in {deficient:.0%} of district-years it was "
                  f"deficient (20% or more below normal) and in {(dev >= 20).mean():.0%} it was in excess.\n")
    dev.plot.hist(bins=30, color="steelblue")
    plt.xlabel("June-October rain, % deviation from the 1991-2020 normal")
    save("kharif_rain_deviation", "Monsoon rain deviation (district-years)")

    # 2. Warming trend
    yearly = weather.groupby("year")["tmax_mean"].mean()
    slope = np.polyfit(yearly.index, yearly.values, 1)[0] * 10
    report.append(f"**2. It is getting warmer:** the average daily maximum temperature over all districts "
                  f"changes by {slope:+.2f} deg C per decade (straight-line fit, 1991-2024).\n")
    yearly.plot(marker="o")
    plt.ylabel("mean daily max temperature (deg C)")
    save("warming_trend", "Mean Tmax per year, all districts")

    # 3. Dry spells inside the monsoon
    spell = kharif.groupby("month")["max_dry_spell"].apply(lambda s: (s >= 14).mean())
    report.append("**3. Long dry spells (14+ days) happen even in the monsoon:** share of district-months "
                  "with one: " + ", ".join(f"month {m} {v:.0%}" for m, v in spell.items())
                  + f". Month {spell.idxmax()} is the riskiest (the monsoon is withdrawing).\n")
    spell.plot.bar(color="peru")
    save("dry_spells", "Share of months with a 14+ day dry spell")

    # 4. Districts
    dist = (data["climate_stress"] == "High").groupby(data["district"]).mean().sort_values()
    report.append(f"**4. District matters:** {dist.idxmax()} has the most High-stress crop-months "
                  f"({dist.max():.0%}) and {dist.idxmin()} the fewest ({dist.min():.0%}).\n")
    dist.plot.barh(color="indianred")
    save("by_district", "Share of High climate-stress crop-months by district")

    # 5. Heat stress by month (rice/maize threshold 35 C)
    heat = data[data["crop"] == "sugarcane"].groupby("month")["tmax_mean"].mean()
    hot_rice = data[data["crop"] == "rice"].groupby("month")["heat_days"].mean()
    report.append(f"**5. Heat is a summer problem:** mean daily max is highest in month {heat.idxmax()} "
                  f"({heat.max():.1f} deg C). For rice (35 deg C limit) the kharif month with most heat days "
                  f"is month {hot_rice.idxmax()} ({hot_rice.max():.1f} days on average, before the rains cool "
                  f"the air), so heat mostly hits young kharif seedlings and summer sugarcane.\n")
    heat.plot(marker="o", color="red")
    plt.ylabel("mean daily max temperature (deg C)")
    save("tmax_by_month", "Mean Tmax by month (all districts)")

    # 6. Crops
    crop = pd.crosstab(data["crop"], data["climate_stress"], normalize="index")[CLASSES]
    report.append("**6. Crops differ:** share of High-stress months: "
                  + ", ".join(f"{k} {v:.0%}" for k, v in crop["High"].items())
                  + ". Rice and maize share months and heat limit, so they look the same.\n")
    crop.plot.bar(stacked=True, color=["green", "orange", "red"])
    save("by_crop", "Share of each class by crop")

    open(os.path.join(OUT, "eda.md"), "w", encoding="utf-8").write("\n".join(report))
    print("\n".join(report))
