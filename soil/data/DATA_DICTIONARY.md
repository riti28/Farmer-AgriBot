# Data dictionary - Soil Health (crop suitability)

## Source and provenance
| Item | Source | How we got it |
|---|---|---|
| Soil properties (0-30 cm) | ISRIC **SoilGrids 2.0** REST API, 250 m maps (https://rest.isric.org/soilgrids/v2.0/docs ; about: https://www.isric.org/explore/soilgrids) | `fetch_data.py`, free, no key; 3 x 3 grid of points 0.08 degrees apart around each district point; points with no data (towns, water) skipped -> 76 points |
| Yearly weather 2015-2024 | NASA POWER daily API (https://power.larc.nasa.gov/docs/services/api/temporal/daily/) | `fetch_data.py`, summed / averaged per calendar year |
| Crop requirements | FAO **ECOCROP** database (https://www.fao.org/land-water/resources/tools/databases/ecocrop/en), values read from the full database file `EcoCrop_DB.csv` published at https://github.com/OpenCLIM/ecocrop | typed into `ECOCROP` in `make_dataset.py` |

Districts (9): Mandya, Mysuru, Raichur, Dharwad, Belagavi, Hassan, Shivamogga, Kalaburagi, Bengaluru Rural
(points in `fetch_data.py`, the same as in the teammate's zip, checked to lie inside each district).

## `data/soil_raw.csv` (76 points)
| Column | Unit | Meaning (SoilGrids property, depth-weighted mean of 0-5, 5-15, 15-30 cm) |
|---|---|---|
| district, lat, lon | -, degrees | point |
| phh2o | pH | soil pH in water |
| soc | g/kg | soil organic carbon (10 g/kg = 1%) |
| nitrogen | g/kg | total nitrogen |
| sand, silt, clay | % | particle size fractions |
| cec | cmol(c)/kg | cation exchange capacity (how many nutrients the soil can hold) |

## `data/weather_yearly.csv` (9 districts x 10 years)
`district, year, rain_mm` (total rain, mm), `temp_c` (mean daily temperature, deg C).

## `data/soil_data.csv` (3,800 rows = 76 points x 10 years x 5 crops)
All columns above plus:
| Column | Meaning |
|---|---|
| crop | rice, maize, ragi, cotton, sugarcane |
| **texture_class** (engineered) | heavy if clay >= 40%, light if sand >= 70%, else medium (simplified USDA texture triangle, matching ECOCROP's light/medium/heavy) |
| **c_to_n** (engineered) | soc / nitrogen: carbon-to-nitrogen ratio, a sign of organic-matter quality |
| **aridity_index** (engineered) | De Martonne aridity index = rain_mm / (temp_c + 10); low = dry climate |
| rule_label | label from the rule before noise (only for error analysis) |
| **suitability** | **target**: Suitable / Moderately suitable / Not suitable (rule label + 10% noise) |

**What the Transformer reads:** the 11 numbers (7 soil + rain, temperature, c_to_n, aridity_index), scaled with the
training mean and spread, each as one token; crop + texture_class (one-hot) as one more token.

**Why these engineered features?** ECOCROP describes soil needs as light/medium/heavy texture, not raw percentages, so
the texture class speaks the crop's language. The aridity index joins rain and heat into one "how dry is this place"
number used in climate classification. C:N shows whether organic matter is well decomposed; it is informative for the
model but is NOT used in the label rule.

## ECOCROP values used (optimal range / absolute range)
| Crop (ECOCROP name) | Temperature C | Rain mm/year | pH | Texture optimal / allowed |
|---|---|---|---|---|
| Rice (Oryza sativa) | 20-30 / 10-36 | 1500-2000 / 1000-4000 | 5.5-7.0 / 4.5-9.0 | wide / wide |
| Maize (Zea mays) | 18-33 / 10-47 | 600-1200 / 400-1800 | 5.0-7.0 / 4.5-8.5 | not given (any) |
| Ragi (Eleusine coracana ssp. coracana) | 18-30 / 8-35 | 500-1100 / 300-4300 | 6.0-7.0 / 5.5-8.2 | medium / heavy, medium, light |
| Cotton (Gossypium hirsutum) | 22-36 / 15-42 | 750-1200 / 450-1500 | 6.0-7.5 / 5.0-9.5 | heavy, medium / heavy, medium, light |
| Sugarcane (Saccharum officinarum) | 24-37 / 15-41 | 1500-2000 / 1000-5000 | 5.0-8.0 / 4.5-9.0 | not given (any) |

## Label rule (rule-derived)
Each of pH, texture, yearly rain and mean temperature scores 2 (optimal), 1 (absolute range only) or 0 (outside).
Any 0 -> **Not suitable**; all 2 -> **Suitable**; otherwise **Moderately suitable**. Then 10% random label noise (seed 42).

## Limitations
- **Rule-derived labels, not field trials or yields.** The model learns ECOCROP's ranges applied to real data.
- **Rainfed only:** irrigation is not counted, so canal-irrigated rice and sugarcane in Mandya show as Not suitable.
- SoilGrids values are model predictions at 250 m, not lab tests; its organic carbon looks too high for Indian
  croplands (median 1.1%). Use a Soil Health Card when available.
- One NASA POWER weather point per district; ECOCROP ranges are global, not variety-specific.
- **What we did NOT use from the zip:** the Kaggle "Crop Recommendation" table (no district, no source) and the
  "Karnataka crop production" table (no raw download or receipt) - see the main README.
