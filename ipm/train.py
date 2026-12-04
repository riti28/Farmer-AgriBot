"""
Step 3: Train a NEURAL NETWORK that predicts pest_risk (Low / Medium / High).

We compare:
  - Dummy baseline   : always guesses the most common label (the "no AI" score)
  - Neural net       : 1 hidden layer of 32 neurons (old model)
  - Deep neural net  : 3 hidden layers 64 -> 32 -> 16, early stopping (old best model)
  - Improved neural net: settings chosen ONLY by 5-fold cross-validation on the TRAINING set
    (a few layer sizes / alpha values, and a soft-voting ensemble of 5 networks with different seeds)
The test set is used ONCE, after the choice is made. Then the best model is re-tested on 3 sites
it never saw. All networks are scikit-learn MLPClassifiers (MLP = multi-layer perceptron).

We also compute the "ceiling": how often the noise-free rule label equals the noisy label on the
test set. 10% of labels were changed at random, so no model can be right on those rows.

Outputs: results/results.csv, results/cv_results.csv, results/confusion_<model>.png,
         models/best_model.joblib
Run:     python train.py   (~10 minutes: cross-validation trains many networks)
"""
import os
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save plots to files, no window needed
import matplotlib.pyplot as plt

from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import VotingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (accuracy_score, f1_score, precision_score, recall_score,
                             roc_auc_score, ConfusionMatrixDisplay)
from make_dataset import risk_for_crop

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
os.makedirs(os.path.join(HERE, "models"), exist_ok=True)

# 1. Load data and pick input columns (X) and the answer column (y)
data = pd.read_csv(os.path.join(HERE, "data", "pest_data.csv"))
TEXT_COLS = ["crop", "crop_stage"]          # location-free, so it works anywhere
NUMBER_COLS = ["temp", "humidity", "rainfall"]
X = data[TEXT_COLS + NUMBER_COLS]
y = data["pest_risk"].to_numpy(dtype=object)  # plain Python strings

# 2. Stratified split: 80% train, 20% test, same Low/Medium/High mix in both
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# 3. Text -> 0/1 columns (one-hot). Numbers -> same scale (neural nets need this)
prepare = ColumnTransformer([
    ("text", OneHotEncoder(handle_unknown="ignore"), TEXT_COLS),
    ("numbers", StandardScaler(), NUMBER_COLS),
])


def pipeline(model):
    return Pipeline([("prepare", prepare), ("model", model)])


def mlp(sizes, alpha, seed=42):
    """A bigger network trained to the end (no early stopping); alpha = weight penalty."""
    return MLPClassifier(hidden_layer_sizes=sizes, alpha=alpha, max_iter=3000,
                         early_stopping=False, random_state=seed)


# 4. Choose the improved network with 5-fold cross-validation on the TRAINING set only
CANDIDATES = {
    "MLP 64-32-16, alpha 0.001": mlp((64, 32, 16), 1e-3),
    "MLP 128-64-32, alpha 0.0001": mlp((128, 64, 32), 1e-4),
    "MLP 128-64-32, alpha 0.001": mlp((128, 64, 32), 1e-3),
    "MLP 128-64-32, alpha 0.01": mlp((128, 64, 32), 1e-2),
    "MLP 256-128-64, alpha 0.001": mlp((256, 128, 64), 1e-3),
}
folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_rows = []
for name, model in CANDIDATES.items():
    scores = cross_val_score(pipeline(model), X_train, y_train, cv=folds, scoring="accuracy")
    cv_rows.append({"candidate": name, "cv_accuracy": round(scores.mean(), 4), "cv_std": round(scores.std(), 4)})
    print(f"CV {name:32s} {scores.mean():.4f} +/- {scores.std():.4f}")
best_single = max(cv_rows, key=lambda r: r["cv_accuracy"])["candidate"]

# Soft-voting ensemble: 5 copies of the best single network with different random seeds,
# their probabilities are averaged
base = CANDIDATES[best_single]
ensemble = VotingClassifier([(f"seed{s}", clone(base).set_params(random_state=s)) for s in range(5)],
                            voting="soft")
ens_name = f"Ensemble of 5 x {best_single.replace('MLP ', '')}"
scores = cross_val_score(pipeline(ensemble), X_train, y_train, cv=folds, scoring="accuracy")
cv_rows.append({"candidate": ens_name, "cv_accuracy": round(scores.mean(), 4), "cv_std": round(scores.std(), 4)})
print(f"CV {ens_name:32s} {scores.mean():.4f} +/- {scores.std():.4f}")
pd.DataFrame(cv_rows).to_csv(os.path.join(HERE, "results", "cv_results.csv"), index=False)

chosen = max(cv_rows, key=lambda r: r["cv_accuracy"])
chosen_model = ensemble if chosen["candidate"] == ens_name else CANDIDATES[chosen["candidate"]]
print(f"Chosen by cross-validation: {chosen['candidate']} (CV accuracy {chosen['cv_accuracy']:.4f})")

# 5. Train every model on the full training set and test ONCE on the test set
MODELS = {
    "Dummy baseline": DummyClassifier(strategy="most_frequent"),
    # early_stopping keeps 10% of training data aside and stops when it stops improving
    "Neural net": MLPClassifier(hidden_layer_sizes=(32,), max_iter=2000,
                                early_stopping=True, random_state=42),
    "Deep neural net": MLPClassifier(hidden_layer_sizes=(64, 32, 16), max_iter=2000,
                                     early_stopping=True, random_state=42),
    "Improved neural net": chosen_model,
}

results = []
best_f1, best_name, best_model = -1, None, None
for name, model in MODELS.items():
    pipe = pipeline(model).fit(X_train, y_train)
    pred = pipe.predict(X_test)
    proba = pipe.predict_proba(X_test)            # columns in pipe.classes_ order (sorted)

    row = {"model": name,
           "accuracy": round(accuracy_score(y_test, pred), 3),
           "precision_macro": round(precision_score(y_test, pred, average="macro", zero_division=0), 3),
           "recall_macro": round(recall_score(y_test, pred, average="macro"), 3),
           "macro_f1": round(f1_score(y_test, pred, average="macro"), 3),  # every class counts equally
           "roc_auc_ovr": round(roc_auc_score(y_test, proba, multi_class="ovr", labels=pipe.classes_), 3)}
    print(row)
    results.append(row)

    # Confusion matrix picture: rows = true label, columns = predicted label
    ConfusionMatrixDisplay.from_predictions(y_test, pred, labels=["Low", "Medium", "High"])
    plt.title(name)
    plt.savefig(os.path.join(HERE, "results", f"confusion_{name.replace(' ', '_')}.png"), dpi=100)
    plt.close()

    if row["macro_f1"] > best_f1:
        best_f1, best_name, best_model = row["macro_f1"], name, pipe

# 6. The ceiling: on how many test rows is the noisy label still the true rule label?
test_rows = data.loc[X_test.index]
rule = [risk_for_crop(r.crop, r.temp, r.humidity, r.rainfall, r.crop_stage) for r in test_rows.itertuples()]
ceiling = float(np.mean(np.array(rule) == y_test))
best_acc = next(r["accuracy"] for r in results if r["model"] == best_name)
print(f"Ceiling (noise-free rule = noisy label on the test set): {ceiling:.3f}; "
      f"{best_name} reaches {best_acc / ceiling:.1%} of it")

# 7. Does it work in places it has NEVER seen? Train the best model without
#    3 sites (one per continent) and test only on those sites.
UNSEEN = ["Can Tho", "Lubbock", "Soroti"]
is_unseen = data["site"].isin(UNSEEN).to_numpy()
unseen_pipe = pipeline(clone(MODELS[best_name])).fit(X[~is_unseen], y[~is_unseen])
pred = unseen_pipe.predict(X[is_unseen])
proba = unseen_pipe.predict_proba(X[is_unseen])
results.append({"model": f"{best_name} (unseen sites: {', '.join(UNSEEN)})",
                "accuracy": round(accuracy_score(y[is_unseen], pred), 3),
                "precision_macro": round(precision_score(y[is_unseen], pred, average="macro", zero_division=0), 3),
                "recall_macro": round(recall_score(y[is_unseen], pred, average="macro"), 3),
                "macro_f1": round(f1_score(y[is_unseen], pred, average="macro"), 3),
                "roc_auc_ovr": round(roc_auc_score(y[is_unseen], proba, multi_class="ovr",
                                                   labels=unseen_pipe.classes_), 3)})
print(results[-1])
results.append({"model": "Ceiling (noise-free rule label = noisy label, test set)", "accuracy": round(ceiling, 3)})

pd.DataFrame(results).to_csv(os.path.join(HERE, "results", "results.csv"), index=False)
joblib.dump(best_model, os.path.join(HERE, "models", "best_model.joblib"))
print(f"Best model: {best_name} (macro-F1={best_f1:.3f}) saved to models/best_model.joblib")
