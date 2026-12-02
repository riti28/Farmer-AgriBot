"""
Step 3: Exploratory data analysis (EDA) of the crop-suitability dataset.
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
CLASSES = ["Suitable", "Moderately suitable", "Not suitable"]
COLOURS = ["green", "orange", "red"]
report = ["# EDA - Crop suitability (Soil Health)", ""]


def save(name, title):
    """Save the current plot and link it in the report."""
    plt.title(title)
    plt.savefig(os.path.join(OUT, f"eda_{name}.png"), dpi=110, bbox_inches="tight")
    plt.close()
    report.append(f"![{title}](eda_{name}.png)\n")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    data = pd.read_csv(os.path.join(HERE, "data", "soil_data.csv"))
    points = data.drop_duplicates(["lat", "lon"])
    report.append(f"{len(data):,} rows = {len(points)} SoilGrids points in {data['district'].nunique()} districts "
                  f"x {data['year'].nunique()} years ({data['year'].min()}-{data['year'].max()}) x "
                  f"{data['crop'].nunique()} crops.\n")

    counts = data["suitability"].value_counts().reindex(CLASSES)
    report += ["## Class balance", "",
               "\n".join(f"- {c}: {n:,} ({n / len(data):.0%})" for c, n in counts.items()), ""]
    counts.plot.bar(color=COLOURS)
    save("class_balance", "Rows per class")

    missing = data.isna().sum()
    report += ["## Missing values", "",
               "No missing values (SoilGrids points with no data, e.g. towns or lakes, were skipped in fetch_data.py)."
               if missing.sum() == 0 else "\n".join(f"- {c}: {n}" for c, n in missing[missing > 0].items()), ""]

    report += ["## Findings", ""]
    # 1. Crops
    share = pd.crosstab(data["crop"], data["suitability"], normalize="index")[CLASSES]
    report.append("**1. Rainfed rice and sugarcane are mostly Not suitable:** share Not suitable = "
                  + ", ".join(f"{k} {v:.0%}" for k, v in share["Not suitable"].items())
                  + ". ECOCROP needs at least 1000 mm of rain a year for them, which most districts do not get "
                  "without irrigation; ragi and maize fit the rainfall best.\n")
    share.plot.bar(stacked=True, color=COLOURS)
    save("by_crop", "Share of each class by crop")

    # 2. Rain by district
    rain = data.drop_duplicates(["district", "year"]).groupby("district")["rain_mm"]
    report.append(f"**2. Rainfall differs a lot between districts and years:** mean yearly rain is highest in "
                  f"{rain.mean().idxmax()} ({rain.mean().max():.0f} mm) and lowest in {rain.mean().idxmin()} "
                  f"({rain.mean().min():.0f} mm); the biggest year-to-year swing is in {(rain.max() - rain.min()).idxmax()}.\n")
    data.drop_duplicates(["district", "year"]).boxplot(column="rain_mm", by="district", rot=45)
    plt.suptitle("")
    plt.ylabel("rain (mm/year)")
    save("rain_by_district", "Yearly rain by district (2015-2024)")

    # 3. pH by district
    ph = points.groupby("district")["phh2o"].mean().sort_values()
    report.append(f"**3. Soil pH:** SoilGrids pH (0-30 cm) ranges from {points['phh2o'].min()} to "
                  f"{points['phh2o'].max()}; the most acidic district on average is {ph.idxmin()} ({ph.min():.1f}) "
                  f"and the least acidic is {ph.idxmax()} ({ph.max():.1f}).\n")
    ph.plot.barh(color="purple")
    plt.xlabel("mean soil pH")
    save("ph_by_district", "Mean soil pH by district (SoilGrids)")

    # 4. Texture
    texture = pd.crosstab(points["district"], points["texture_class"])
    report.append("**4. Texture:** soil points per texture class: "
                  + ", ".join(f"{k} {v}" for k, v in points["texture_class"].value_counts().items())
                  + f". Mean clay is {points['clay'].mean():.0f}% and mean sand {points['sand'].mean():.0f}%.\n")
    texture.plot.bar(stacked=True)
    save("texture_by_district", "Soil texture class of the SoilGrids points")

    # 5. Organic carbon looks high
    soc = points["soc"]
    report.append(f"**5. SoilGrids organic carbon looks high for Indian croplands:** median {soc.median():.1f} g/kg "
                  f"({soc.median() / 10:.1f}%), while the Soil Health Card calls above 0.75% 'high' and many "
                  f"Karnataka farm soils test low or medium. This is a known limitation of global maps, so organic "
                  f"carbon is NOT used in the label rule.\n")
    soc.plot.hist(bins=20, color="saddlebrown")
    plt.xlabel("organic carbon (g/kg)")
    save("soc_histogram", "SoilGrids organic carbon of the points")

    # 6. Years
    yearly = (data["rule_label"] == "Not suitable").groupby(data["year"]).mean()
    report.append(f"**6. Dry years change the answer:** the share of Not suitable rows (by the rule) was highest "
                  f"in {yearly.idxmax()} ({yearly.max():.0%}) and lowest in {yearly.idxmin()} ({yearly.min():.0%}), "
                  f"so the same field can move between classes from year to year.\n")

    open(os.path.join(OUT, "eda.md"), "w", encoding="utf-8").write("\n".join(report))
    print("\n".join(report))
