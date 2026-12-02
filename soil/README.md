# Farmer AgriBot - Soil Health module (crop suitability)

Part of the group project *Farmer AgriBot*. This folder predicts whether a crop is **Suitable, Moderately suitable
or Not suitable** for a field in Karnataka (rainfed), from **real soil** (ISRIC SoilGrids) and **real weather**
(NASA POWER), using FAO ECOCROP crop requirements. Tab 2 is the shared **Ask AgriBot** chatbot (`../chatbot/`).

> Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer.

**Live app: https://farmer-agribot-soil.streamlit.app/** (branch `soil-health`, main file `soil/app.py`, Python 3.13)

Coverage: 5 crops (rice, maize, ragi, cotton, sugarcane) x 9 districts (Mandya, Mysuru, Raichur, Dharwad, Belagavi,
Hassan, Shivamogga, Kalaburagi, Bengaluru Rural) x 10 years (2015-2024). No API keys anywhere.

## Run order (from the repo root; data, model and results are committed, so you can jump to step 6)
| Step | Command | Output |
|---|---|---|
| 1 | `python soil/fetch_data.py` (~25 min, SoilGrids allows ~5 calls/min) | `data/soil_raw.csv`, `data/weather_yearly.csv` |
| 2 | `python soil/make_dataset.py` | `data/soil_data.csv` (3,800 rows) |
| 3 | `python soil/eda.py` | `results/eda.md`, `results/eda_*.png` |
| 4 | `python soil/train.py` | `results/results.csv`, `results/confusion_*.png`, `results/error_analysis.md`, `models/best_model.joblib` |
| 5 | `python soil/predict.py` | example prediction with live data |
| 6 | `streamlit run soil/app.py` | web app (English / ಕನ್ನಡ labels) |

Setup: `pip install -r soil/requirements.txt` (Python 3.13).

## Results (stratified 80/20 split, random_state=42, 760 test rows)
| Model | Accuracy | Precision (macro) | Recall (macro) | Macro-F1 | ROC-AUC (OvR) |
|---|---|---|---|---|---|
| Dummy (most frequent) | 0.428 | 0.143 | 0.333 | 0.200 | 0.500 |
| **Decision Tree** | **0.880** | **0.877** | **0.872** | **0.874** | **0.913** |
| KNN (k=15) | 0.755 | 0.751 | 0.763 | 0.755 | 0.881 |
| Logistic Regression | 0.595 | 0.600 | 0.601 | 0.600 | 0.738 |

The **Decision Tree** is saved as the best model. With 10% random label noise, about 0.90 accuracy is the ceiling.
Error analysis (`results/error_analysis.md`): 91 wrong test rows; 75 are noisy labels (the model agreed with the
rule), 12 are near an ECOCROP range limit, 4 are real model mistakes. EDA: `results/eda.md` (6 findings with plots).

## What the features mean
Raw: soil pH, organic carbon, nitrogen, sand, silt, clay, CEC, yearly rain, mean temperature.
Engineered: **texture class** (light/medium/heavy, as ECOCROP uses), **aridity index** (rain / (temp + 10)),
**C:N ratio** (organic matter quality). Details and citations: `data/DATA_DICTIONARY.md`; explanations and viva
questions: `LEARN.md`.

## Important limitations
- **Rule-derived labels** (ECOCROP ranges + 10% noise), not field trials or yields.
- **Rainfed only**: irrigated rice and sugarcane (e.g. Mandya canal areas) come out Not suitable.
- SoilGrids values are 250 m model estimates, not lab tests; organic carbon looks too high for Indian farms.
