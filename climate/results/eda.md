# EDA - Climate stress (Climate Resilience)

10,098 rows (crop x district x month in the field), 9 districts, 5 crops, years 1991-2024.

## Class balance

- Low: 5,422 (54%)
- Medium: 3,016 (30%)
- High: 1,660 (16%)

![Rows per class](eda_class_balance.png)

## Missing values

No missing values.

## Findings

**1. Monsoon (June-October) rain swings a lot:** in 22% of district-years it was deficient (20% or more below normal) and in 21% it was in excess.

![Monsoon rain deviation (district-years)](eda_kharif_rain_deviation.png)

**2. It is getting warmer:** the average daily maximum temperature over all districts changes by +0.08 deg C per decade (straight-line fit, 1991-2024).

![Mean Tmax per year, all districts](eda_warming_trend.png)

**3. Long dry spells (14+ days) happen even in the monsoon:** share of district-months with one: month 6 10%, month 7 6%, month 8 9%, month 9 13%, month 10 31%. Month 10 is the riskiest (the monsoon is withdrawing).

![Share of months with a 14+ day dry spell](eda_dry_spells.png)

**4. District matters:** Raichur has the most High-stress crop-months (27%) and Dharwad the fewest (12%).

![Share of High climate-stress crop-months by district](eda_by_district.png)

**5. Heat is a summer problem:** mean daily max is highest in month 4 (37.0 deg C). For rice (35 deg C limit) the kharif month with most heat days is month 6 (2.9 days on average, before the rains cool the air), so heat mostly hits young kharif seedlings and summer sugarcane.

![Mean Tmax by month (all districts)](eda_tmax_by_month.png)

**6. Crops differ:** share of High-stress months: cotton 16%, maize 19%, ragi 17%, rice 17%, sugarcane 15%. Rice and maize share months and heat limit, so they look the same.

![Share of each class by crop](eda_by_crop.png)
