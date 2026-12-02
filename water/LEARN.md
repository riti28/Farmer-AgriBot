# LEARN - Water Conservation module, explained simply

## 1. The problem
A farmer wants to know: *"Do I need to irrigate my crop this week, and how much?"* Too little water lowers yield;
too much wastes scarce borewell and canal water. We predict the **irrigation need** of one crop for one week as
**Low / Medium / High**, and also show the crop's water need in mm.

## 2. The data (all real, all free)
- **NASA POWER** gives daily weather from satellites and weather models for any point on Earth: max/min temperature,
  humidity, wind, sunshine energy and rain. We downloaded 2015-2024 for 9 Karnataka districts (`fetch_data.py`).
- Nobody publishes "irrigation need" labels for Karnataka fields, so we **make the labels with a published method**
  (FAO-56) and say so clearly. This is called a *rule-derived label*.

## 3. How water need is calculated (FAO-56)
1. **ET0** (reference evapotranspiration): how much water a standard grass field would lose in this weather. The
   FAO Penman-Monteith equation uses temperature, humidity, wind, sunshine and altitude. Hot, dry, sunny, windy = high ET0.
2. **Kc** (crop coefficient): how thirsty this crop is at this stage compared with grass. Small seedlings use less
   (Kc ~0.3), a crop at flowering uses more (Kc ~1.2).
3. **ETc = Kc x ET0** = the crop's water need for the week.
4. **Effective rain** = 80% of the rain (some runs off or drains away).
5. **rain_cover = effective rain / ETc**. If rain covers >= 75% -> Low need; 25-75% -> Medium; < 25% -> High.

## 4. Feature engineering (why each feature)
The model reads **14 days** (last week + this week), each day with 8 values:
| Daily value | Why it helps |
|---|---|
| max/min temperature, humidity, wind, sunshine, rain | the raw weather from NASA POWER |
| `et0` (engineered) | the day's "drying power" of the weather, FAO-56 Penman-Monteith |
| `vpd` (engineered) | vapour pressure deficit: how dry the air is; leaves lose water faster in dry air |
Plus **crop** and **crop stage** as 0/1 columns (they give the model the crop coefficient indirectly).
Reading days instead of weekly totals lets the model see *how* the rain fell (one storm or many showers) and
whether last week was wet (water may still be in the soil).

## 5. The model: an LSTM neural network (deep learning)
Each part of Farmer AgriBot uses a different neural network: IPM an MLP, Soil a Transformer, Water an **LSTM**,
Climate a CNN.
- An **LSTM** (Long Short-Term Memory) is a *recurrent* network: it reads the 14 days **one at a time** and keeps a
  "memory" (16 or 32 numbers). Gates inside the LSTM decide what to remember (a big rain) and what to forget.
- After day 14 the memory is joined with the crop and stage and passed through a small dense layer -> 3 scores ->
  softmax -> probabilities of Low / Medium / High.
- Training (`model.py`, PyTorch): Adam optimiser, cross-entropy loss, mini-batches of 64, 40 passes; 10% of the
  training rows are kept aside and the weights with the lowest validation loss are kept (early stopping idea).
- Each daily value is scaled with the training mean and spread (the same numbers are saved in `preprocess.json`).
- The trained network is exported to **ONNX**, so the app runs it with `onnxruntime` and does not need PyTorch.
- We compare a **Dummy** baseline (always the most common class) and two LSTM sizes (16 and 32 memory cells).
We split 80% train / 20% test, **stratified** (same class mix in both) with `random_state=42`.

## 6. Metrics
- **Accuracy**: share of test weeks predicted correctly.
- **Precision / Recall (macro)**: for each class, how many predicted X were really X / how many real X we found; averaged over classes.
- **Macro-F1**: the balance of precision and recall, averaged so every class counts equally (fair when classes are unequal).
- **ROC-AUC (one-vs-rest)**: how well the model's probabilities rank one class above the others (0.5 = guessing, 1 = perfect).
- **Confusion matrix**: a table of real vs predicted class; the diagonal is correct.

## 7. Why an LSTM fits this problem
Water need depends on **how weather adds up over days** (7 days of ET0 against 7 days of rain). An LSTM is built for
sequences: its memory can add up rain and drying power day by day. The smaller LSTM (16 cells) is as good as the
bigger one, so we keep the smaller, faster model. With 10% random label noise, about 90% accuracy is the ceiling.

## 8. Error analysis
`results/error_analysis.md` lists wrong test predictions with a reason: most are **noisy labels** (the model was
right by the rule, but the label was randomly changed), then weeks **near a cut-off** (rain cover close to 25% or 75%).

## 9. Limitations (say these in the viva!)
- Labels come from a rule, not from measured irrigation or soil moisture.
- Rice field water (puddling, percolation) is not counted; season dates are fixed; one weather point per district.

## 10. Viva questions
1. What is ET0 and which weather inputs does it need?
2. What is a crop coefficient (Kc) and why does it change with crop stage?
3. How do you get the crop water need from ET0?
4. What is effective rainfall and why not use all the rain?
5. How were the Low / Medium / High labels made? Why is that a limitation?
6. Why did you add 10% label noise?
7. Name three engineered features and why each helps.
8. What is an LSTM and how is it different from an MLP?
9. What does stratified splitting do?
10. Why report macro-F1 and not only accuracy?
11. What does ROC-AUC one-vs-rest mean for 3 classes?
12. Why did you export the network to ONNX? What does the app need to run it?
13. What is the most common reason for errors in your error analysis?
14. How does the app get 14 days of live weather, and what can you do with no internet (past weeks)?
15. Which water-saving practices does the app suggest for rice, and where do they come from?
