# Farmer AgriBot - Soil Health module (crop suitability)

Part of the group project *Farmer AgriBot*. This folder predicts whether a crop is **Suitable, Moderately suitable
or Not suitable** for a field in Karnataka (rainfed), from **real soil** (ISRIC SoilGrids) and **real weather**
(NASA POWER), using FAO ECOCROP crop requirements. The model is a small **Transformer neural network**
(self-attention, the architecture behind LLMs). Tab 2 is the shared **Ask AgriBot** chatbot (`../chatbot/`).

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
| 4 | `python soil/train.py` | `results/results.csv`, `results/confusion_*.png`, `results/error_analysis.md`, `models/best_model.onnx`, `models/preprocess.json` |
| 5 | `python soil/predict.py` | example prediction with live data |
| 6 | `streamlit run soil/app.py` | web app |

Setup: `pip install -r soil/requirements.txt` (Python 3.13). Only `train.py` also needs PyTorch: `pip install torch`
(the app runs the exported ONNX model with onnxruntime).

## Results (stratified 80/20 split, random_state=42, 760 test rows)
| Model | Accuracy | Precision (macro) | Recall (macro) | Macro-F1 | ROC-AUC (OvR) |
|---|---|---|---|---|---|
| Dummy (most frequent) | 0.428 | 0.143 | 0.333 | 0.200 | 0.500 |
| Transformer (1 attention layer) | 0.872 | 0.873 | 0.863 | 0.867 | 0.917 |
| **Transformer (2 attention layers)** | **0.879** | **0.879** | **0.872** | **0.875** | **0.917** |

The **2-layer Transformer** is saved as the best model (`models/best_model.onnx`). With 10% random label noise,
about 0.90 accuracy is the ceiling. Each of the 11 numbers becomes a token; the crop + texture become one more token;
self-attention lets pH "look at" the crop. Error analysis (`results/error_analysis.md`): 92 wrong test rows; 76 are
noisy labels (the model agreed with the rule) and 16 are near an ECOCROP range limit; none is a plain model mistake. EDA: `results/eda.md` (6 findings with plots).

## What the features mean
Raw: soil pH, organic carbon, nitrogen, sand, silt, clay, CEC, yearly rain, mean temperature.
Engineered: **texture class** (light/medium/heavy, as ECOCROP uses), **aridity index** (rain / (temp + 10)),
**C:N ratio** (organic matter quality). Details and citations: `data/DATA_DICTIONARY.md`; explanations and viva
questions: `LEARN.md`.

## Important limitations
- **Rule-derived labels** (ECOCROP ranges + 10% noise), not field trials or yields.
- **Rainfed only**: irrigated rice and sugarcane (e.g. Mandya canal areas) come out Not suitable.
- SoilGrids values are 250 m model estimates, not lab tests; organic carbon looks too high for Indian farms.
