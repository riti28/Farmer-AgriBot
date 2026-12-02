# Data dictionary - Water Conservation (irrigation need)

## Source and provenance
| Item | Source | How we got it |
|---|---|---|
| Daily weather 2015-2024 | NASA POWER daily API, community AG (https://power.larc.nasa.gov/docs/services/api/temporal/daily/) | `fetch_data.py`, free, no API key |
| Grid elevation | NASA POWER response (`geometry.coordinates[2]`) | `fetch_data.py` |
| ET0 formula | FAO Irrigation and Drainage Paper 56, Allen et al. 1998, eq. 6-39 (https://www.fao.org/4/x0490e/x0490e06.htm) | computed in `make_dataset.py` |
| Crop coefficients Kc | FAO-56 Table 12 (https://www.fao.org/4/x0490e/x0490e0b.htm) | typed into `CROPS` |
| Effective rain | FAO CROPWAT "fixed percentage" method, 80% (see FAO training manual 3, https://www.fao.org/4/s2022e/s2022e08.htm) | `EFFECTIVE_RAIN = 0.8` |

**Districts (9) and points (lat, lon):** Mandya (12.82, 76.76), Mysuru (12.12, 76.68), Raichur (15.77, 76.76),
Dharwad (15.26, 75.25), Belagavi (15.81, 74.86), Hassan (13.31, 76.26), Shivamogga (13.69, 75.24),
Kalaburagi (17.33, 76.83), Bengaluru Rural (13.07, 77.80). These are the points from the teammate's zip; we checked that each
lies inside its district. NASA POWER data are on a ~0.5 degree grid, so one point stands for a large area.

## `data/weather_daily.csv` (32,877 rows: 9 districts x 3,653 days)
| Column | Unit | Meaning |
|---|---|---|
| date | YYYY-MM-DD | day |
| district, lat, elevation_m | -, degrees, m | place; elevation of the NASA grid cell |
| T2M_MAX, T2M_MIN | deg C | daily max / min air temperature at 2 m |
| RH2M | % | relative humidity at 2 m |
| WS2M | m/s | wind speed at 2 m |
| ALLSKY_SFC_SW_DWN | MJ/m2/day | solar radiation reaching the ground |
| PRECTOTCORR | mm/day | rainfall (bias-corrected) |

## `data/water_data.csv` (one row per district x year x crop-week)
| Column | Unit | Meaning |
|---|---|---|
| district, year, week | - | week 1-52 of the year (day of year // 7 + 1, week 53 merged into 52) |
| crop | - | rice, maize, ragi, cotton, sugarcane |
| crop_stage | - | initial, development, mid_season, late_season (15/25/40/20% of the season) |
| tmax, tmin, humidity, wind, radiation | as above | 7-day means |
| rain_mm | mm | 7-day rain total |
| **et0_mm** (engineered) | mm/week | FAO-56 Penman-Monteith reference ET summed over the week |
| **vpd_kpa** (engineered) | kPa | mean vapour pressure deficit = how "thirsty" the air is |
| **dry_days** (engineered) | days | days in the week with < 1 mm rain |
| **rain_prev_week** (engineered) | mm | rain of the previous week (soil may still be wet) |
| kc | - | FAO-56 crop coefficient for the stage (not a model input) |
| etc_mm | mm/week | crop water need = kc x et0_mm (not a model input) |
| net_need_mm | mm/week | max(0, etc - 0.8 x rain) (not a model input) |
| rule_label | Low/Medium/High | label from the rule before noise (used only in error analysis) |
| **irrigation_need** | Low/Medium/High | **target** (rule label + 10% noise) |

**Why these engineered features?** ET0 combines heat, sun, wind and dry air into the one number agronomists use for
water demand (FAO-56). VPD is the main driver of how fast leaves lose water. Dry days and last week's rain tell
how evenly the rain fell and whether the soil is still wet, which weekly totals alone hide.

## What the LSTM actually reads
For every row of `water_data.csv` the model reads the **14 daily rows** (previous week + this week) from
`weather_daily.csv` with 8 values per day: T2M_MAX, T2M_MIN, RH2M, WS2M, ALLSKY_SFC_SW_DWN, PRECTOTCORR and the
engineered daily **et0** and **vpd** (built by `make_dataset.day_sequences`), plus crop and crop stage (one-hot).
The weekly columns above are used for the labels, the EDA and the error analysis.

## Crop calendar and Kc (FAO-56 Table 12)
| Crop | Kc ini / mid / end | Season | Sowing week |
|---|---|---|---|
| Rice | 1.05 / 1.20 / 0.75 | 17 weeks (~120 days) | 26 (late June, kharif) |
| Maize | 0.30 / 1.20 / 0.50 | 16 weeks | 25 |
| Ragi (finger millet; FAO-56 "millet") | 0.30 / 1.00 / 0.30 | 16 weeks | 29 (mid-July) |
| Cotton | 0.35 / 1.15 / 0.60 | 24 weeks | 25 |
| Sugarcane | 0.40 / 1.25 / 0.75 | 52 weeks | 2 (January planting) |
Season lengths and sowing weeks are typical Karnataka values (UAS Bengaluru package of practices); **VERIFY** for your zone.

## Label rule (rule-derived)
`rain_cover = min(1, 0.8 x rain_mm / etc_mm)`; **Low** if rain_cover >= 0.75, **Medium** if 0.25-0.75, **High** if < 0.25.
The 75% / 25% cut-offs are our own choice (rain meets "most" / "little" of the need); FAO gives the method for the
water balance, not these classes. Then 10% of rows get a random different label (`numpy` seed 42).

## Limitations
- **Rule-derived labels, not measured irrigation.** The model learns our FAO-56-based rule; real need also depends on
  soil water storage, irrigation method and the farmer's water source.
- Rice percolation and puddling water are not included, so rice need is under-estimated.
- One NASA POWER grid point per district; no soil or irrigation data; fixed sowing dates.
- In the app, ET0 for typed-in values is computed from 7-day means (training used daily values), a small difference.
