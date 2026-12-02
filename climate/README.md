# Farmer AgriBot - Climate Resilience module (climate stress)

Part of the group project *Farmer AgriBot*. This folder rates the **climate stress (Low / Medium / High)** of a crop
in a Karnataka district for a month, comparing **real NASA POWER weather** with the district's **1991-2020 normal**
(rain deviation, dry spells, heat days), and suggests matching climate-resilient practices (short-duration and
drought-tolerant varieties, contingency crops, mulching, farm ponds, crop insurance, agromet advisories).
Tab 2 is the shared **Ask AgriBot** chatbot (`../chatbot/`).

> Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer.

**Live app: https://farmer-agribot-climate.streamlit.app/** (branch `climate-resilience`, main file `climate/app.py`, Python 3.13)

Coverage: 5 crops x 9 districts x 34 years (1991-2024), monthly. No API keys anywhere.

## Run order (from the repo root; data, model and results are committed, so you can jump to step 6)
| Step | Command | Output |
|---|---|---|
| 1 | `python climate/fetch_data.py` | `data/weather_daily.csv` (111,771 days) |
| 2 | `python climate/make_dataset.py` | `data/climate_data.csv` (10,098 crop-months), `data/normals_1991_2020.csv` |
| 3 | `python climate/eda.py` | `results/eda.md`, `results/eda_*.png` |
| 4 | `python climate/train.py` | `results/results.csv`, `results/confusion_*.png`, `results/error_analysis.md`, `models/best_model.joblib` |
| 5 | `python climate/predict.py` | example prediction with the last 30 days of weather |
| 6 | `streamlit run climate/app.py` | web app (English / ಕನ್ನಡ labels) |

Setup: `pip install -r climate/requirements.txt` (Python 3.13).

## Results (stratified 80/20 split, random_state=42, 2,020 test rows)
| Model | Accuracy | Precision (macro) | Recall (macro) | Macro-F1 | ROC-AUC (OvR) |
|---|---|---|---|---|---|
| Dummy (most frequent) | 0.537 | 0.179 | 0.333 | 0.233 | 0.500 |
| **Decision Tree** | **0.892** | **0.892** | **0.846** | **0.864** | **0.904** |
| KNN (k=15) | 0.737 | 0.726 | 0.668 | 0.688 | 0.847 |
| Logistic Regression | 0.609 | 0.609 | 0.500 | 0.505 | 0.700 |

The **Decision Tree** is saved as the best model. Error analysis: 218 wrong test rows; 204 are noisy labels, 5 near
a threshold, 9 model mistakes. EDA (`results/eda.md`): monsoon rain was deficient in 22% of district-years; 14+ day
dry spells are most common in October; Raichur has the most High-stress months.

## Features
Raw: month, rain, rainy days, mean Tmax, normal rain, crop. Engineered: **rain deviation %** vs normal,
**longest dry spell**, **heat days** above the crop's limit, **Tmax anomaly**. See `data/DATA_DICTIONARY.md` and `LEARN.md`.

## Important limitations
- **Rule-derived labels** (IMD categories, 14-day dry spell, crop heat limits, 10% noise), not observed crop damage.
- One weather grid point per district; fixed crop months; ECOCROP heat limits used for daily Tmax.
