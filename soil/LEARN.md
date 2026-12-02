# LEARN - Soil Health module, explained simply

## 1. The problem
*"Will this crop do well on my soil and in my district's rainfall?"* We rate a crop on a field as **Suitable,
Moderately suitable or Not suitable** (for rainfed farming) and compare all 5 crops at once.

## 2. The data (all real, all free)
- **SoilGrids** (ISRIC): a world map of soil properties made from thousands of soil samples and machine learning.
  We asked its free REST API for pH, organic carbon, nitrogen, sand, silt, clay and CEC at 81 points (9 per district);
  76 had data. Values are averaged over 0-30 cm, the root zone of most field crops.
- **NASA POWER**: yearly rain and mean temperature 2015-2024 for each district.
- **FAO ECOCROP**: for each crop, the optimal and absolute range of temperature, rain, pH and soil texture.

## 3. Why not the zip's dataset?
The teammate's zip trained on the Kaggle "Crop Recommendation" table (N, P, K, temperature, humidity, pH, rainfall ->
22 crops). It has **no location and no documented source**, so it cannot be called Karnataka data, and its very high
scores (~99%) only show that the table is easy to separate. We replaced it with real soil and weather for real
Karnataka points and a published crop-requirement database.

## 4. Feature engineering
| Feature | Why |
|---|---|
| `texture_class` (light / medium / heavy) | ECOCROP describes soil needs this way |
| `aridity_index` = rain / (temperature + 10) | De Martonne's index: one number for "how dry" a place is |
| `c_to_n` = organic carbon / nitrogen | organic matter quality; gives the model soil-health information |

## 5. Label rule
For pH, texture, rain and temperature: optimal = 2 points, inside the absolute range = 1, outside = 0.
Any 0 -> Not suitable; all 2 -> Suitable; else Moderately suitable. Then 10% random noise.

## 6. The model: a small Transformer (deep learning)
Each part of Farmer AgriBot uses a different neural network: IPM an MLP, Soil a **Transformer**, Water an LSTM,
Climate a CNN.
- A Transformer is the architecture behind LLMs. Here it works on a table ("FT-Transformer" idea): each of the 11
  numbers (pH, organic carbon, nitrogen, sand, silt, clay, CEC, rain, temperature, C:N, aridity) is turned into a
  **token** (a vector of 16 numbers); the crop and soil texture become one more token; a special **[CLS]** token is added.
- **Self-attention** lets every token look at every other token and decide which ones matter, so the model can
  learn combinations such as "pH 8.2 is fine for cotton but too high for ragi".
- After 1 or 2 attention layers the [CLS] token goes through a dense layer -> 3 scores -> softmax.
- Training (`model.py`, PyTorch): Adam, cross-entropy, mini-batches of 64, 100 passes, early stopping on 10% of the
  training rows; numbers scaled with the training mean and spread. Exported to **ONNX** and run with `onnxruntime`.
- We compare a **Dummy** baseline with a 1-layer and a 2-layer Transformer; stratified 80/20 split, random_state=42;
  accuracy, macro precision/recall/F1, ROC-AUC (one-vs-rest), confusion matrices. The 2-layer model wins.

## 7. Limitations
Rule-derived labels; rainfed only; SoilGrids is a model, not a lab test (its organic carbon looks too high);
one weather point per district; ECOCROP ranges are global, not for specific Karnataka varieties.

## 8. Viva questions
1. What is SoilGrids and how is it different from a Soil Health Card?
2. Why did you average 0-5, 5-15 and 15-30 cm, and how did you weight them?
3. Why were 5 of the 81 points dropped?
4. What is FAO ECOCROP? Give the optimal rain range for ragi.
5. Explain the suitability rule. Why is any 0 point "Not suitable"?
6. Why does rice come out Not suitable in Mandya, where farmers grow it?
7. What is the De Martonne aridity index?
8. Why was the Kaggle crop recommendation dataset in the zip not used?
9. What is self-attention, and what are the tokens in your soil Transformer?
10. What is CEC and why does it matter for fertilizer?
11. What does a confusion matrix tell you that accuracy does not?
12. What did the error analysis show?
13. How does the app load live data, and what happens if SoilGrids is slow?
14. Which soil problems can the chatbot explain (acid, saline, low organic carbon) and from which sources?
15. How would you validate this with real field data?
