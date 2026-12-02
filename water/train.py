"""
Step 4: Train and compare 4 models for IRRIGATION NEED (Low / Medium / High).
  Dummy baseline, Decision Tree, KNN, Logistic Regression (no neural networks here).
Each model is a scikit-learn Pipeline: one-hot encode text columns + scale numbers -> model.
Stratified 80/20 split, random_state=42. The best model by macro-F1 is saved.

Outputs: results/results.csv, results/confusion_<model>.png, results/error_analysis.md,
         models/best_model.joblib
Run: python train.py
"""
import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")   # hides a harmless Windows warning from KNN
import joblib
import matplotlib
matplotlib.use("Agg")                     # save plots to files, no window
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = "water_data.csv"
TARGET = "irrigation_need"
CLASSES = ["Low", "Medium", "High"]
TEXT_COLS = ["crop", "crop_stage"]
NUMBER_COLS = ["tmax", "tmin", "humidity", "wind", "radiation", "rain_mm", "rain_prev_week",
               "et0_mm", "vpd_kpa", "dry_days"]
SHOW_COLS = ["district", "year", "week", "crop", "crop_stage", "rain_mm", "etc_mm"]   # in error table

MODELS = {
    "Dummy (most frequent)": DummyClassifier(strategy="most_frequent"),
    "Decision Tree": DecisionTreeClassifier(max_depth=10, min_samples_leaf=5, random_state=42),
    "KNN (k=15)": KNeighborsClassifier(n_neighbors=15),
    "Logistic Regression": LogisticRegression(max_iter=3000),
}


def near_threshold(row):
    """True if the rule value is within 0.1 of a class cut-off (rain covers 25% or 75% of need)."""
    cover = min(1.0, 0.8 * row["rain_mm"] / row["etc_mm"])
    return abs(cover - 0.75) < 0.1 or abs(cover - 0.25) < 0.1


def make_pipeline(model):
    prepare = ColumnTransformer([("text", OneHotEncoder(handle_unknown="ignore"), TEXT_COLS),
                                 ("numbers", StandardScaler(), NUMBER_COLS)])
    return Pipeline([("prepare", prepare), ("model", model)])


def reason(row):
    if row[TARGET] != row["rule_label"]:
        return f"noisy label (rule says {row['rule_label']})"
    if near_threshold(row):
        return "near a class cut-off"
    return "model mistake"


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "models"), exist_ok=True)
    data = pd.read_csv(os.path.join(HERE, "data", DATA_FILE))
    X, y = data[TEXT_COLS + NUMBER_COLS], data[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    results, fitted = [], {}
    for name, model in MODELS.items():
        pipe = make_pipeline(model).fit(X_train, y_train)
        pred = pipe.predict(X_test)
        proba = pipe.predict_proba(X_test)
        results.append({
            "model": name,
            "accuracy": accuracy_score(y_test, pred),
            "precision_macro": precision_score(y_test, pred, average="macro", zero_division=0),
            "recall_macro": recall_score(y_test, pred, average="macro"),
            "macro_f1": f1_score(y_test, pred, average="macro"),
            "roc_auc_ovr": roc_auc_score(y_test, proba, multi_class="ovr", labels=pipe.classes_),
        })
        fitted[name] = pipe
        ConfusionMatrixDisplay.from_predictions(y_test, pred, labels=CLASSES, cmap="Greens")
        plt.title(name)
        plt.savefig(os.path.join(HERE, "results", f"confusion_{name.split(' (')[0].replace(' ', '_').lower()}.png"),
                    dpi=110, bbox_inches="tight")
        plt.close()

    table = pd.DataFrame(results).round(3)
    table.to_csv(os.path.join(HERE, "results", "results.csv"), index=False)
    print(table.to_string(index=False))

    best = table.sort_values("macro_f1", ascending=False).iloc[0]["model"]
    joblib.dump(fitted[best], os.path.join(HERE, "models", "best_model.joblib"))
    print("Best model (macro-F1):", best)

    # Error analysis: which test rows did the best model get wrong, and why?
    test = data.loc[X_test.index].copy()
    test["predicted"] = fitted[best].predict(X_test)
    wrong = test[test["predicted"] != test[TARGET]].copy()
    wrong["reason"] = wrong.apply(reason, axis=1)
    counts = wrong["reason"].str.replace(r" \(rule says .*\)", "", regex=True).value_counts()
    lines = [f"# Error analysis - {best}", "",
             f"{len(wrong)} of {len(test)} test rows are wrong ({len(wrong) / len(test):.1%}).", "",
             "| Reason pattern | Count |", "|---|---|"]
    lines += [f"| {r} | {c} |" for r, c in counts.items()]
    lines += ["", "*noisy label* = the 10% random label noise changed this row, so the model was "
              "actually right by the rule. *near a class cut-off* = the value is close to a "
              "threshold, so a small error flips the class.", "",
              "## 20 wrong test predictions", "",
              "| " + " | ".join(SHOW_COLS + [TARGET, "predicted", "reason"]) + " |",
              "|" + "---|" * (len(SHOW_COLS) + 3)]
    for _, r in wrong.head(20).iterrows():
        lines.append("| " + " | ".join(str(r[c]) for c in SHOW_COLS + [TARGET, "predicted", "reason"]) + " |")
    open(os.path.join(HERE, "results", "error_analysis.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(counts.to_string())
