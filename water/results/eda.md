# EDA - Irrigation need (Water Conservation)

11,241 rows (district x year x crop-week), 9 districts, 5 crops, years 2015-2024.

## Class balance

- Low: 4,768 (42%)
- Medium: 2,691 (24%)
- High: 3,782 (34%)

![Rows per class](eda_class_balance.png)

## Missing values

No missing values.

## Findings

**1. Sugarcane needs irrigation most often** (51% of its weeks are High) because it stays in the field through the dry summer; kharif crops (sown in June) are mostly Low because the monsoon covers their need.

![Share of each class by crop](eda_by_crop.png)

**2. Rain is larger than ET0 only in weeks 23-42** (the monsoon, about June to October). Mean weekly ET0 is 48 mm at its peak (week 14, hot summer) and 23 mm at its lowest.

![Average weekly rain and ET0 by week of year](eda_rain_vs_et0.png)

**3. District matters:** Raichur has the most High weeks (46%) and Shivamogga the fewest (24%).

![Share of High irrigation-need weeks by district](eda_by_district.png)

**4. ET0 rises with heat, sun and dry air:** correlation with ET0 is tmax +0.93, radiation +0.78, vpd_kpa +0.91, wind +0.03, humidity -0.86. So VPD and radiation are useful engineered/raw features.

![Correlation of weather features with ET0](eda_et0_drivers.png)

**5. Rain is very uneven:** 18% of crop-weeks have less than 1 mm of rain, while the wettest 10% of weeks have more than 85 mm. That is why weekly decisions matter more than seasonal totals.

![Distribution of weekly rain](eda_rain_histogram.png)

**6. Crop stage:** share of High weeks by stage: development 35%, initial 39%, late_season 48%, mid_season 24%. mid_season has the fewest High weeks even though it has the largest Kc: for kharif crops it falls in the wettest monsoon weeks, so timing matters more than Kc.
