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
| Feature | Why it helps |
|---|---|
| `et0_mm` | One number that sums up the weather's "drying power" (FAO-56) |
| `vpd_kpa` | Vapour pressure deficit: how dry the air is; leaves lose water faster in dry air |
| `dry_days` | 30 mm in one storm is less useful than 5 mm on 6 days; counts rainless days |
| `rain_prev_week` | Rain last week may still be in the soil |
| `crop`, `crop_stage` | Give the model the crop coefficient indirectly |

## 5. Models
All models are scikit-learn **Pipelines**: `OneHotEncoder` turns text (crop, stage) into 0/1 columns, `StandardScaler`
puts numbers on the same scale (KNN and Logistic Regression need this), then the model.
- **Dummy**: always says the most common class. Any real model must beat it.
- **Decision Tree**: a flow chart of yes/no questions ("is rain < 12 mm?"). Easy to explain.
- **KNN**: looks at the 15 most similar weeks in the training data and takes a vote.
- **Logistic Regression**: a weighted sum of features turned into probabilities; draws straight-line boundaries.
We split 80% train / 20% test, **stratified** (same class mix in both) with `random_state=42`.

## 6. Metrics
- **Accuracy**: share of test weeks predicted correctly.
- **Precision / Recall (macro)**: for each class, how many predicted X were really X / how many real X we found; averaged over classes.
- **Macro-F1**: the balance of precision and recall, averaged so every class counts equally (fair when classes are unequal).
- **ROC-AUC (one-vs-rest)**: how well the model's probabilities rank one class above the others (0.5 = guessing, 1 = perfect).
- **Confusion matrix**: a table of real vs predicted class; the diagonal is correct.

## 7. Why the Decision Tree wins
The rule is a **ratio** (rain / need) with sharp cut-offs. A tree can make sharp cut-offs and combine features
("rain < X **and** ET0 > Y"). Logistic regression can only draw straight lines, so it misses the ratio shape.
With 10% random label noise, about 90% accuracy is the best any model can get.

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
8. Why do KNN and Logistic Regression need scaling but a Decision Tree does not?
9. What does stratified splitting do?
10. Why report macro-F1 and not only accuracy?
11. What does ROC-AUC one-vs-rest mean for 3 classes?
12. Why did the Decision Tree beat Logistic Regression here?
13. What is the most common reason for errors in your error analysis?
14. How does the app get live weather, and what happens with no internet?
15. Which water-saving practices does the app suggest for rice, and where do they come from?
