# LEARN - Climate Resilience module, explained simply

## 1. The problem
Rainfed farmers in Karnataka face late monsoons, long dry spells, very heavy rain and heat. We rate each month a crop
is in the field as **Low / Medium / High climate stress**, compared with what is *normal* for that district, and show
matching climate-resilient practices (short-duration varieties, mulching, farm ponds, insurance, ...).

## 2. The data (all real, all free)
- **NASA POWER** daily max temperature, mean temperature and rain, **1991-2024** (34 years), for 9 districts.
- **Normal** = the 1991-2020 average for that district and month (the 30-year period used by IMD and the WMO).
- Labels are **rule-derived** from IMD rainfall categories, the CRIDA dry-spell idea and crop heat limits.

## 3. Feature engineering (why each feature)
| Feature | How | Why |
|---|---|---|
| `rain_dev_pct` | 100 x (rain - normal) / normal | "20% less rain than usual" means the same in Raichur and Shivamogga |
| `max_dry_spell` | longest run of days with < 2.5 mm | two dry weeks can kill a crop even if the monthly total looks fine |
| `heat_days` | days with Tmax >= the crop's limit | counts damaging days, not just the average |
| `tmax_anomaly` | mean Tmax - normal Tmax | an unusually hot month |

## 4. Label rule
Stress points: rain deficient (IMD: 20% or more below normal) +1, large deficient (60% below) +2, large excess
(60% above) +1, dry spell of 14+ days +1, 5+ heat days +1 (10+: +2). Rain points only count in months with a normal
of at least 50 mm. 0 points = Low, 1 = Medium, 2+ = High. Then 10% random label noise.

## 5. The model: a 1D CNN (deep learning)
Each part of Farmer AgriBot uses a different neural network: IPM an MLP, Soil a Transformer, Water an LSTM,
Climate a **1D CNN** (convolutional neural network).
- Input: the month as **31 days x 4 values**: rain as a share of the month's normal rain, max temperature minus the
  crop's heat limit, a dry-day counter (days in a row without rain) and a real-day flag (months shorter than 31 days
  are padded with zeros).
- A **convolution filter** is a small window (5 or 7 days) that slides along the month and lights up for a pattern,
  such as "a week of hot days" or "a long dry run". Two convolution layers with ReLU are stacked.
- **Pooling** keeps, for every filter, its strongest signal (max) and its average (mean) over the month.
- These are joined with the crop, the normal rain and a wet-month flag and go through a small dense layer -> 3 scores.
- Training (`model.py`, PyTorch): Adam, cross-entropy, mini-batches of 64, 100 passes, early stopping on 10% of the
  training rows. Exported to **ONNX** and run with `onnxruntime` in the app.
- We compare a **Dummy** baseline and two CNN sizes (16 filters / 5-day window, 32 filters / 7-day window);
  stratified 80/20 split, `random_state=42`; accuracy, macro precision, recall and F1, ROC-AUC one-vs-rest,
  confusion matrices. The CNN is a bit weaker on the **Medium** class, which depends on exact thresholds.

## 6. EDA highlights (see `results/eda.md`)
Monsoon rain is deficient in about one district-year in five; long dry spells are most common in October when the
monsoon withdraws; Raichur (north-east dry zone) has the most high-stress months.

## 7. Limitations
- Rule-derived labels, not measured crop damage. One weather point per district. Fixed crop months.
- ECOCROP heat limits are mean-temperature limits used here for daily Tmax (a simplification).

## 8. Viva questions
1. What is a climate normal and why 1991-2020?
2. How does IMD define deficient, large deficient and excess rain?
3. What is a rainy day according to IMD?
4. Why is a dry spell feature useful when you already have monthly rain?
5. Why do rain points only count when normal rain is at least 50 mm?
6. Where do the crop heat limits come from?
7. Why are rice and maize rows almost identical?
8. Explain the stress-point rule. Is it a prediction of the future?
9. How does a 1D convolution filter work, and why are max and mean pooling both used?
10. What does the confusion matrix show for the Medium class?
11. What are most of the errors in the error analysis caused by?
12. How does the app turn the last 30 days of weather into the CNN input?
13. Name three climate-resilient practices the chatbot can explain and their sources.
14. What is PMFBY and how does a farmer report a local crop loss?
15. What would you need to turn this into a real early-warning system?
