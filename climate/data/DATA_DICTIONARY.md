# Data dictionary - Climate Resilience (climate stress)

## Source and provenance
| Item | Source | How we got it |
|---|---|---|
| Daily weather 1991-2024 | NASA POWER daily API, community AG (https://power.larc.nasa.gov/docs/services/api/temporal/daily/) | `fetch_data.py`, free, no API key |
| Normal period | 1991-2020, the current 30-year WMO climate normal | computed in `make_dataset.py` |
| Rain categories | IMD glossary: normal -19% to +19%, deficient -20% to -59%, large deficient/scanty -60% to -99%, excess >= +20%, large excess >= +60% (https://imdpune.gov.in/Reports/glossary.pdf) | `stress_points()` |
| Rainy day | IMD: a day with >= 2.5 mm rain | `RAINY_DAY_MM` |
| Dry spell of 2 weeks | ICAR-CRIDA district contingency plans treat 2+ week breaks in the monsoon as dry spells needing action (e.g. https://www.icar-crida.res.in/CP/Karnataka/UAS,%20Raichur/KA10-Raichur%203.2.2011.pdf) | `>= 14` days |
| Crop heat limits | rice 35 C at flowering (review, https://pmc.ncbi.nlm.nih.gov/articles/PMC9834771/); maize 35 C (CIMMYT review, https://pmc.ncbi.nlm.nih.gov/articles/PMC7885763/); ragi 35, cotton 42, sugarcane 41 C = FAO ECOCROP absolute maximum temperature (https://www.fao.org/land-water/resources/tools/databases/ecocrop/en) | `CROPS[...]["heat_c"]` |

Districts and points: same 9 as the Soil and Water modules (Mandya, Mysuru, Raichur, Dharwad, Belagavi, Hassan,
Shivamogga, Kalaburagi, Bengaluru Rural); see `fetch_data.py`.

## `data/weather_daily.csv` (111,771 rows: 9 districts x 12,419 days)
| Column | Unit | Meaning |
|---|---|---|
| date, district | - | day and place |
| T2M_MAX | deg C | daily maximum air temperature at 2 m |
| T2M | deg C | daily mean air temperature |
| PRECTOTCORR | mm/day | rainfall (bias-corrected) |

## `data/humidity_monthly.csv` (3,672 rows: 9 districts × 34 years × 12 months)

`district, year, month, humidity_pct`. The last column is monthly mean relative humidity (%) at 2 m
from NASA POWER's monthly agricultural point API (`RH2M`). Regenerate with `climate/fetch_humidity.py`.
The crop recommender joins this table to the existing crop records on district, year and month.

## `data/normals_1991_2020.csv`
`district, month, normal_rain_mm` (mean monthly rain 1991-2020), `normal_tmax` (mean daily max, deg C).

## `data/climate_data.csv` (one row per crop x district x year x month the crop is in the field)
| Column | Unit | Meaning |
|---|---|---|
| crop | - | rice, maize (Jun-Oct), ragi (Jul-Nov), cotton (Jun-Nov), sugarcane (all 12 months) |
| district, year, month | - | |
| rain_mm | mm | rain in the month |
| tmax_mean | deg C | mean daily max temperature |
| rainy_days | days | days with >= 2.5 mm |
| **max_dry_spell** (engineered) | days | longest run of days with < 2.5 mm |
| normal_rain_mm, normal_tmax | mm, deg C | 1991-2020 normal for that district and month |
| **rain_dev_pct** (engineered) | % | 100 x (rain - normal) / normal |
| **tmax_anomaly** (engineered) | deg C | tmax_mean - normal_tmax |
| **heat_days** (engineered) | days | days with Tmax >= the crop's heat limit |
| stress_points, rule_label | - | rule score and label before noise (only for error analysis) |
| **climate_stress** | Low/Medium/High | **target** (rule label + 10% noise) |

**Why these engineered features?** A farmer feels "less rain than usual", "no rain for weeks" and "unusually hot",
not raw totals. Deviation from the district's own normal makes Raichur and Shivamogga comparable; dry-spell length
captures how rain is spread within the month; heat days count damage to the crop, not just the average temperature.

## What the CNN actually reads
For every row of `climate_data.csv` the model reads the **daily rows of that month** from `weather_daily.csv`,
padded to 31 days, with 4 values per day (built by `make_dataset.day_channels`): rain / normal monthly rain (capped
at 1), (Tmax - crop heat limit) / 5, a dry-day counter / 14 and a real-day flag; plus crop (one-hot), normal rain / 100
and a wet-month flag. The monthly columns above are used for the labels, the EDA, the error analysis and the app summary.

## Label rule (rule-derived)
Points: deficient rain (<= -20%) +1, large deficient (<= -60%) +2, large excess (>= +60%) +1, dry spell >= 14 days +1,
heat days >= 5 +1 (>= 10: +2). Rain and dry-spell points only count when the month's normal rain is >= 50 mm.
**Low** = 0 points, **Medium** = 1, **High** = 2 or more. Then 10% random label noise (seed 42).
The point values and the 5/10 heat-day and 50 mm cut-offs are our own choices.

## Limitations
- **Rule-derived labels, not observed crop damage or yield loss.**
- One NASA POWER grid point (~50 km) per district; local rain can be very different.
- Fixed crop months; the real season shifts with sowing date. Rice and maize share months and heat limit, so their rows look alike.
- ECOCROP maximum temperatures are for mean temperature ranges; using them for daily Tmax is a simplification.
- The live app uses the last 30 days, compared with the calendar-month normal of the last day's month.
