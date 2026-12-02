# Ask AgriBot - the shared chatbot

One chatbot for all four parts of Farmer AgriBot (IPM, Soil Health, Water Conservation, Climate Resilience).
This folder is **identical** on every branch (`main`, `soil-health`, `water-conservation`, `climate-resilience`).

- `rag.py` - the same logic as `ipm/rag.py`: **hybrid search** (0.7 x meaning embeddings from `BAAI/bge-small-en-v1.5`
  via fastembed + 0.3 x TF-IDF words), farmer-word **SYNONYMS** (extended with soil, water and climate words),
  top-3 passages, a score **threshold**, the **2-4 best sentences** cited [1][2][3], "Not in my documents" +
  3 suggested topics + "Ask your local KVK", and an **optional Groq LLM** only if `GROQ_API_KEY` is set.
- `corpus/` - 118 notes: the 49 IPM notes (copied unchanged) + 24 soil + 22 water + 23 climate notes in our own words.
  Each note starts with `Title:`, `URL:` (exact page or PDF) and `Org:`. Sources and their status: `SOURCES.md`.
- `chat_ui.py` - the Streamlit chat tab, disclaimer and "tips" used by every app.
- `kannada.py` - label helper `t()`; the apps are English only, the Kannada word list is kept for later use.
- `modules.py` - lets the root app import `ipm/`, `soil/`, `water/`, `climate/` side by side.
- `eval.py` + `eval/questions.csv` - 52 IPM + 32 soil + 30 water + 30 climate questions + 10 off-topic.
- `models/chunk_embeddings.npz` - cached note embeddings (rebuilt automatically if the notes change).

Run: `python chatbot/rag.py "my soil is salty"` and `python chatbot/eval.py` (from the repo root).

## Evaluation on the combined corpus (`eval/results.md`, no LLM)
| Module | Questions | Hit@3 | Answered | Off-topic refused | Grounded |
|---|---|---|---|---|---|
| IPM | 52 | 0.96 | 0.98 | - | 0.79 |
| Soil | 32 | 0.91 | 1.00 | - | 0.81 |
| Water | 30 | 0.93 | 1.00 | - | 0.80 |
| Climate | 30 | 1.00 | 1.00 | - | 0.90 |
| Off-topic | 10 | - | - | 9/10 | 0.90 |
| **All** | **154** | **0.95** | **0.99** | **9/10** | **0.82** |

*Hit@3* = a correct note is in the top 3. *Answered* = not "Not in my documents". *Grounded* = cites a correct note
**and** contains the key fact (or refuses an off-topic question).

**Threshold re-tuned to 0.48** (IPM's own app keeps 0.47). On the combined corpus off-topic and answerable scores
overlap: the highest off-topic score is 0.626 ("recipe for ragi mudde", which matches the ragi notes) and the lowest
answerable score is 0.478. At 0.48, 99% of answerable questions are answered and 9/10 off-topic ones refused; a higher
threshold refuses more real questions without refusing the ragi-recipe one. Honest caveats: we wrote the questions
ourselves, the threshold, one synonym and one note title were adjusted after looking at these same questions, and
IPM grounded (0.79) is the same as IPM's own app on its farmer set.

## Optional LLM (never required)
Set `GROQ_API_KEY` (environment variable, or Streamlit Cloud **Manage app → ⋮ → Settings → Secrets**:
`GROQ_API_KEY = "your_key"`). The LLM then rewrites the answer only from the retrieved passages; for unmatched
questions it may give general info labelled "⚠️ Not from our documents – general info, confirm with your KVK".
