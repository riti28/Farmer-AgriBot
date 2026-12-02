# Farmer AgriBot (integrated)

A group project for Karnataka farmers with four parts and one shared chatbot. Plain Python, PyTorch (training only),
onnxruntime, Streamlit, fastembed; **no API keys needed**; English only.

> Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer.

| Part | Folder | What it predicts | Branch | Live app |
|---|---|---|---|---|
| Integrated Pest Management | `ipm/` | pest risk - **MLP** neural network + "Ask IPM" | `ipm` | https://farmer-agribot-ipm.streamlit.app/ |
| Soil Health | `soil/` | crop suitability - **Transformer** (self-attention) on SoilGrids soil + weather | `soil-health` | https://farmer-agribot-soil.streamlit.app/ |
| Water Conservation | `water/` | weekly irrigation need - **LSTM** on 14 days of daily weather (FAO-56 labels) | `water-conservation` | https://farmer-agribot-water.streamlit.app/ |
| Climate Resilience | `climate/` | monthly climate stress - **1D CNN** on the month's daily weather vs the 1991-2020 normal | `climate-resilience` | https://farmer-agribot-climate.streamlit.app/ |
| **Integrated app** | `app.py` + all folders | all four predictors + one shared "Ask AgriBot" chat | `main` | https://farmer-agribot.streamlit.app/ |

`chatbot/` (shared "Ask AgriBot": hybrid RAG over 118 notes) is identical on every branch. `ipm/` on `main` is an
exact copy of the `ipm` branch and is not changed.

## Run
```bash
python -m venv .venv            # Python 3.13
# Windows: .venv\Scripts\activate     Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py            # integrated app (sidebar: choose the module)
streamlit run soil/app.py       # or one module on its own (also water/app.py, climate/app.py, ipm/app.py)
python mcp_server.py --test     # bonus MCP server: soil_suitability, irrigation_need, climate_stress, search_agribot_knowledge
python chatbot/eval.py          # chatbot evaluation
```
Each module's README lists its own run order (fetch_data -> make_dataset -> eda -> train -> predict -> app).

## Models: a different neural network in each part (no classical machine learning)
| Part | Network | Why this network |
|---|---|---|
| IPM | MLP (multi-layer perceptron, scikit-learn) | one week of weather + crop stage, a small table |
| Soil | Transformer (self-attention over feature tokens) | lets pH, texture and rain "look at" the crop |
| Water | LSTM (recurrent network) | reads 14 days one at a time and adds up rain and ET0 |
| Climate | 1D CNN (convolutional network) | spots runs of dry or hot days inside the month |
Soil, Water and Climate are trained with PyTorch (`pip install torch`, only for `train.py`) and exported to ONNX;
the apps run them with onnxruntime.

## Results (stratified 80/20 split, random_state=42; best network by macro-F1 is saved)
| Module | Model | Accuracy | Macro-F1 | ROC-AUC (OvR) |
|---|---|---|---|---|
| Soil (3,800 rows) | Dummy baseline | 0.428 | 0.200 | 0.500 |
| | Transformer, 1 attention layer | 0.872 | 0.867 | 0.917 |
| | **Transformer, 2 attention layers** | **0.879** | **0.875** | **0.917** |
| Water (11,241 rows) | Dummy baseline | 0.424 | 0.199 | 0.500 |
| | **LSTM, 16 memory cells** | **0.871** | **0.862** | **0.925** |
| | LSTM, 32 memory cells | 0.871 | 0.860 | 0.925 |
| Climate (10,098 rows) | Dummy baseline | 0.537 | 0.233 | 0.500 |
| | CNN, 16 filters, 5-day window | 0.851 | 0.822 | 0.887 |
| | **CNN, 32 filters, 7-day window** | **0.854** | **0.823** | **0.887** |

All labels are **rule-derived** from published methods (FAO ECOCROP, FAO-56, IMD categories) with 10% random label
noise, so about 0.90 is the ceiling and the networks learn the rules, not field outcomes. IPM results: `ipm/README.md`.

**Ask AgriBot (154 questions, combined corpus, no LLM):** Hit@3 0.95, answered 0.99, off-topic refused 9/10,
grounded 0.82 (details per module in `chatbot/README.md`).

## About the teammate's zip (`Karnataka_AgriBot_Corrected`)
It did **not** contain separate Soil / Water / Climate modules. It was one "crop suitability + knowledge assistant"
project. What we did with each part:

| In the zip | Decision | Why |
|---|---|---|
| 9 district points (lat, lon) and the NASA POWER fetcher | **Kept** (points reused in all 3 modules; we re-fetched with more weather variables and years) | real, reproducible public data |
| `crop_recommendation.csv` (Kaggle, 2,200 rows, 22 crops) | **Replaced** by SoilGrids soil + NASA POWER weather + FAO ECOCROP | no location and no documented source; the zip's own README says it is not Karnataka data |
| `karnataka_real_crop_production.csv` (2,934 rows) | **Not used** | no raw government download or receipt; the zip's README says its provenance is unverified |
| NumPy-from-scratch models incl. MLP / ResNet | **Replaced** by a different PyTorch network per part (Transformer, LSTM, CNN) exported to ONNX | readable standard library code; each part uses a different deep-learning model |
| 26-document BM25 corpus of schemes (with Kannada summaries) | **Reused as leads**: official links (Soil Health Card guidelines, PMKSY-PDMC 2023 guidelines, PMFBY guidelines, UAS Bengaluru varieties book, IIMR ragi practices, ICAR Kharif advisories, UAS Dharwad natural-farming module, MANAGE Karnataka schemes) were re-checked and used for new notes in our own words | unofficial links (e.g. yuvakanaja.in) dropped; schemes outside our 3 topics (Bhoomi, Yeshasvini, scholarships, KCC, e-NAM) not used |
| Kannada words in the UI and retriever | **Not used**: the app is English only (a Kannada label list is kept in `chatbot/kannada.py` for later) | team decision to keep the UI in English |
| FastAPI + HTML UI, custom JSON-RPC MCP server | **Replaced** by Streamlit apps and a FastMCP server | same stack as IPM |
| IPM material (DPPQS AESA guide, NICRA pesticide calculators) | **Ignored** | IPM is final |

## Optional LLM
Not needed. With a free Groq key (`GROQ_API_KEY` in Streamlit **Manage app → ⋮ → Settings → Secrets**) the chatbot
rewrites answers from the retrieved passages only. Never commit the key.

## Deploy (Streamlit Community Cloud, Python 3.13)
share.streamlit.io → **Create app** → **Deploy a public app from GitHub** → repository `riti28/Farmer-AgriBot`, branch and
main file from the table above (`soil/app.py`, `water/app.py`, `climate/app.py`, or `app.py` on `main`) → **Advanced
settings** → Python 3.13 → **Deploy**. Each app installs the `requirements.txt` next to its main file.
