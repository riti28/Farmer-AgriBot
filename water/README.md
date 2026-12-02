# Farmer AgriBot - Water Conservation module (irrigation need)

Part of the group project *Farmer AgriBot*. This folder predicts this week's **irrigation need (Low / Medium / High)**
for a crop in a Karnataka district, from **real NASA POWER weather**, the **FAO-56** crop water method and effective
rain, and shows the crop's water need in mm plus water-saving tips (drip, mulching, AWD in rice). The model is an
**LSTM neural network** (a recurrent network) that reads the last **14 days of daily weather** one day at a time.
Tab 2 is the shared **Ask AgriBot** chatbot (`../chatbot/`).

> Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer.

**Live app: https://farmer-agribot-water.streamlit.app/** (branch `water-conservation`, main file `water/app.py`, Python 3.13)

Coverage: 5 crops (rice, maize, ragi, cotton, sugarcane) x 9 districts x 10 years (2015-2024) of weekly weather.
No API keys anywhere.

## Run order (from the repo root; data, model and results are committed, so you can jump to step 6)
| Step | Command | Output |
|---|---|---|
| 1 | `python water/fetch_data.py` | `data/weather_daily.csv` (32,877 days) |
| 2 | `python water/make_dataset.py` | `data/water_data.csv` (11,241 crop-weeks) |
| 3 | `python water/eda.py` | `results/eda.md`, `results/eda_*.png` |
| 4 | `python water/train.py` | `results/results.csv`, `results/confusion_*.png`, `results/error_analysis.md`, `models/best_model.onnx`, `models/preprocess.json` |
| 5 | `python water/predict.py` | example prediction with live weather |
| 6 | `streamlit run water/app.py` | web app (latest 14 days live, or any past week) |

Setup: `pip install -r water/requirements.txt` (Python 3.13). Only `train.py` also needs PyTorch: `pip install torch`
(the app runs the exported ONNX model with onnxruntime).

## Results (stratified 80/20 split, random_state=42, 2,249 test rows)
| Model | Accuracy | Precision (macro) | Recall (macro) | Macro-F1 | ROC-AUC (OvR) |
|---|---|---|---|---|---|
| Dummy (most frequent) | 0.424 | 0.141 | 0.333 | 0.199 | 0.500 |
| **LSTM (16 memory cells)** | **0.871** | **0.863** | **0.862** | **0.862** | **0.925** |
| LSTM (32 memory cells) | 0.871 | 0.866 | 0.856 | 0.860 | 0.925 |

The **16-cell LSTM** is saved as the best model (`models/best_model.onnx`; 10% label noise caps accuracy near 0.90).
Error analysis: 290 wrong test rows; 179 noisy labels, 84 near the 25% / 75% rain-cover cut-offs, 27 model mistakes.
EDA (`results/eda.md`): rain exceeds ET0 only in monsoon weeks 23-42; sugarcane is High in 51% of its weeks;
Raichur has the most High weeks and Shivamogga the fewest.

## Features
LSTM input = 14 days x 8 daily values: max/min temperature, humidity, wind, solar radiation, rain, and the
engineered **ET0** (FAO-56 Penman-Monteith) and **VPD**; plus crop and crop stage (one-hot). See `data/DATA_DICTIONARY.md` and `LEARN.md`.

## Important limitations
- **Rule-derived labels** (FAO-56 water balance + our 25% / 75% cut-offs + 10% noise), not measured irrigation.
- Rice percolation water is not counted; fixed sowing dates; one weather grid point per district.
