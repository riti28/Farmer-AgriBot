# Farmer AgriBot - Climate Resilience

Part of the group project *Farmer AgriBot*. This folder rates the **climate stress (Low / Medium / High)** of a crop
in a Karnataka district for a month, comparing **real NASA POWER weather** with the district's **1991-2020 normal**
(rain deviation, dry spells, heat days), and suggests matching climate-resilient practices (short-duration and
drought-tolerant varieties, contingency crops, mulching, farm ponds, crop insurance, agromet advisories).
The model is a **1D CNN** (convolutional neural network) that scans the **daily rain and temperature of the month**.
Tab 2 is the shared **Ask AgriBot** chatbot (`../chatbot/`).

> Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer.

**Live app: https://farmer-agribot-climate.streamlit.app/** (branch `climate-resilience`, main file `climate/app.py`, Python 3.13)

Coverage: 5 crops x 9 districts x 34 years (1991-2024), monthly. No API keys anywhere.

## Recommend crops from your weather

Open **Which crop suits the weather?** in either Streamlit app. Select a district and month, then open
**Change the weather** to enter
the average temperature, average daily high, average relative humidity and total rainfall for that month.
You can add rainy days (at least 2.5 mm), the longest dry spell, or the duration and daily high of a sudden
hot spell. Submit again after changing the weather to compare the crop rankings. The existing live and
historical CNN is under **Is the weather hard on my crop?**.

The recommender compares the scenario with eight similar historical months from 1991–2024 for the
selected district and calendar month. It uses the existing crop calendar, weather records, climate
normals and stress rules. Temperature, rainfall, humidity and optional rainfall-pattern inputs help
select comparable months. Daily highs and rain totals are adjusted to represent the scenario, and a
hot spell raises the warmest days to at least the entered high. If you supply a dry spell, the stress
rule uses it directly. Lower mean stress points indicate a better climate fit. Crops with equal scores
share the same rank. The dataset provides rule-derived stress estimates for five crops and has no
observed planting success or yield data.

The committed humidity data comes from NASA POWER monthly `RH2M` at the same district locations
and years. To refresh the file, run `python climate/fetch_humidity.py` from the repo root.

## Run order (from the repo root; data, model and results are committed, so you can jump to step 6)
| Step | Command | Output |
|---|---|---|
| 1 | `python climate/fetch_data.py` | `data/weather_daily.csv` (111,771 days) |
| 2 | `python climate/make_dataset.py` | `data/climate_data.csv` (10,098 crop-months), `data/normals_1991_2020.csv` |
| 3 | `python climate/eda.py` | `results/eda.md`, `results/eda_*.png` |
| 4 | `python climate/train.py` | `results/results.csv`, `results/confusion_*.png`, `results/error_analysis.md`, `models/best_model.onnx`, `models/preprocess.json` |
| 5 | `python climate/predict.py` | example prediction with the last 30 days of weather |
| 6 | `streamlit run climate/app.py` | web app (latest 30 days live, or any past month) |

Setup: `pip install -r climate/requirements.txt` (Python 3.13). Only `train.py` also needs PyTorch: `pip install torch`
(the app runs the exported ONNX model with onnxruntime).

## Results (stratified 80/20 split, random_state=42, 2,020 test rows)
| Model | Accuracy | Precision (macro) | Recall (macro) | Macro-F1 | ROC-AUC (OvR) |
|---|---|---|---|---|---|
| Dummy (most frequent) | 0.537 | 0.179 | 0.333 | 0.233 | 0.500 |
| CNN (16 filters, 5-day window) | 0.851 | 0.843 | 0.806 | 0.822 | 0.887 |
| **CNN (32 filters, 7-day window)** | **0.854** | **0.848** | **0.806** | **0.823** | **0.887** |

The **32-filter CNN** is saved as the best model (`models/best_model.onnx`). Error analysis: 294 wrong test rows;
213 are noisy labels, 56 near a threshold, 25 model mistakes (mostly the Medium class). EDA (`results/eda.md`): monsoon rain was deficient in 22% of district-years; 14+ day
dry spells are most common in October; Raichur has the most High-stress months.

## Features
CNN input = 31 days x 4 daily values: **rain as a share of the month's normal rain**, **max temperature minus the
crop's heat limit**, a **dry-day counter** (days in a row without rain) and a real-day flag; plus the crop, the normal
rain and a wet-month flag. The monthly numbers (rain deviation, longest dry spell, heat days) are shown in the app and
used for the labels. See `data/DATA_DICTIONARY.md` and `LEARN.md`.

## Important limitations
- **Rule-derived labels** (IMD categories, 14-day dry spell, crop heat limits, 10% noise), not observed crop damage.
- One weather grid point per district; fixed crop months; ECOCROP heat limits used for daily Tmax.
