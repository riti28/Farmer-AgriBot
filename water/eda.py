"""
Step 3: Exploratory data analysis (EDA) of the irrigation-need dataset.
Checks class balance and missing values, makes plots and writes the findings
(the numbers in the text are computed from the data, not typed by hand).

Output: results/eda.md + results/eda_*.png
Run: python eda.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
CLASSES = ["Low", "Medium", "High"]
report = ["# EDA - Irrigation need (Water Conservation)", ""]


def save(name, title):
    """Save the current plot and link it in the report."""
    plt.title(title)
    plt.savefig(os.path.join(OUT, f"eda_{name}.png"), dpi=110, bbox_inches="tight")
    plt.close()
    report.append(f"![{title}](eda_{name}.png)\n")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    data = pd.read_csv(os.path.join(HERE, "data", "water_data.csv"))
    report.append(f"{len(data):,} rows (district x year x crop-week), {data['district'].nunique()} districts, "
                  f"{data['crop'].nunique()} crops, years {data['year'].min()}-{data['year'].max()}.\n")

    # Class balance
    counts = data["irrigation_need"].value_counts().reindex(CLASSES)
    report += ["## Class balance", "", "\n".join(f"- {c}: {n:,} ({n / len(data):.0%})" for c, n in counts.items()), ""]
    counts.plot.bar(color=["green", "orange", "red"])
    save("class_balance", "Rows per class")

    # Missing values
    missing = data.isna().sum()
    report += ["## Missing values", "",
               "No missing values." if missing.sum() == 0 else
               "\n".join(f"- {c}: {n}" for c, n in missing[missing > 0].items()), ""]

    report += ["## Findings", ""]
    # 1. Crops
    share = pd.crosstab(data["crop"], data["irrigation_need"], normalize="index")[CLASSES]
    top = share["High"].idxmax()
    report.append(f"**1. {top.capitalize()} needs irrigation most often** ({share.loc[top, 'High']:.0%} of its "
                  f"weeks are High) because it stays in the field through the dry summer; kharif crops "
                  f"(sown in June) are mostly Low because the monsoon covers their need.\n")
    share.plot.bar(stacked=True, color=["green", "orange", "red"])
    save("by_crop", "Share of each class by crop")

    # 2. Rain vs ET0 through the year
    by_week = data.groupby("week")[["rain_mm", "et0_mm"]].mean()
    wet = by_week[by_week["rain_mm"] > by_week["et0_mm"]].index
    report.append(f"**2. Rain is larger than ET0 only in weeks {wet.min()}-{wet.max()}** (the monsoon, "
                  f"about June to October). Mean weekly ET0 is {by_week['et0_mm'].max():.0f} mm at its "
                  f"peak (week {by_week['et0_mm'].idxmax()}, hot summer) and {by_week['et0_mm'].min():.0f} mm "
                  f"at its lowest.\n")
    by_week.plot()
    plt.ylabel("mm per week")
    save("rain_vs_et0", "Average weekly rain and ET0 by week of year")

    # 3. Districts
    dist = (data["irrigation_need"] == "High").groupby(data["district"]).mean().sort_values()
    report.append(f"**3. District matters:** {dist.idxmax()} has the most High weeks ({dist.max():.0%}) and "
                  f"{dist.idxmin()} the fewest ({dist.min():.0%}).\n")
    dist.plot.barh(color="steelblue")
    save("by_district", "Share of High irrigation-need weeks by district")

    # 4. ET0 and its drivers
    corr = data[["et0_mm", "tmax", "radiation", "vpd_kpa", "wind", "humidity"]].corr()["et0_mm"].drop("et0_mm")
    report.append(f"**4. ET0 rises with heat, sun and dry air:** correlation with ET0 is "
                  + ", ".join(f"{k} {v:+.2f}" for k, v in corr.items())
                  + ". So VPD and radiation are useful engineered/raw features.\n")
    corr.plot.bar(color="gray")
    save("et0_drivers", "Correlation of weather features with ET0")

    # 5. Rain is very uneven
    zero = (data["rain_mm"] < 1).mean()
    report.append(f"**5. Rain is very uneven:** {zero:.0%} of crop-weeks have less than 1 mm of rain, "
                  f"while the wettest 10% of weeks have more than {data['rain_mm'].quantile(0.9):.0f} mm. "
                  f"That is why weekly decisions matter more than seasonal totals.\n")
    data["rain_mm"].clip(upper=150).plot.hist(bins=30, color="teal")
    plt.xlabel("rain in the week (mm, capped at 150)")
    save("rain_histogram", "Distribution of weekly rain")

    # 6. Stage
    stage = (data["irrigation_need"] == "High").groupby(data["crop_stage"]).mean()
    report.append(f"**6. Crop stage:** share of High weeks by stage: "
                  + ", ".join(f"{k} {v:.0%}" for k, v in stage.items())
                  + f". {stage.idxmin()} has the fewest High weeks even though it has the largest Kc: "
                  "for kharif crops it falls in the wettest monsoon weeks, so timing matters more than Kc.\n")

    open(os.path.join(OUT, "eda.md"), "w", encoding="utf-8").write("\n".join(report))
    print("\n".join(report))
