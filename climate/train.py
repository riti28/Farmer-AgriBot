"""
Step 4: Train the deep-learning model for CLIMATE STRESS (Low / Medium / High): a 1D CNN
that scans the daily rain and temperature of the month (see model.py).

We compare a Dummy baseline (always the most common class) with two CNN sizes.
Stratified 80/20 split, random_state=42. The best CNN by macro-F1 is exported to ONNX.
Needs PyTorch for training only:  pip install torch

Outputs: results/results.csv, results/confusion_<model>.png, results/error_analysis.md,
         models/best_model.onnx, models/preprocess.json
Run: python train.py
"""
import json
import os
import re
import matplotlib
matplotlib.use("Agg")                     # save plots to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from make_dataset import month_sequences, monthly_table
from model import ClimateCNN, export_onnx, fit, predict_proba

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = "climate_stress"
CLASSES = ["Low", "Medium", "High"]
SHOW_COLS = ["district", "year", "month", "crop", "rain_dev_pct", "max_dry_spell", "heat_days"]   # in error table
MODELS = {"CNN (16 filters, 5-day window)": {"filters": 16, "kernel": 5},
          "CNN (32 filters, 7-day window)": {"filters": 32, "kernel": 7}}
EPOCHS = 100   # passes over the training data


def near_threshold(row):
    """True if a value is close to a rule cut-off (rain -20/-60/+60 %, dry spell 14 days, heat 5/10 days)."""
    wet = row["normal_rain_mm"] >= 50
    return (wet and min(abs(row["rain_dev_pct"] - c) for c in (-20, -60, 60)) < 5) or            (wet and abs(row["max_dry_spell"] - 14) <= 1) or min(abs(row["heat_days"] - c) for c in (5, 10)) <= 1


def reason(row):
    if row[TARGET] != row["rule_label"]:
        return f"noisy label (rule says {row['rule_label']})"
    return "near a class cut-off" if near_threshold(row) else "model mistake"


def score(name, y_true, proba):
    pred = np.array(CLASSES)[proba.argmax(axis=1)]
    ConfusionMatrixDisplay.from_predictions(y_true, pred, labels=CLASSES, cmap="Oranges")
    plt.title(name)
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")      # "CNN (16 filters)" -> "cnn_16_filters"
    plt.savefig(os.path.join(HERE, "results", f"confusion_{slug}.png"), dpi=110, bbox_inches="tight")
    plt.close()
    return {"model": name, "accuracy": accuracy_score(y_true, pred),
            "precision_macro": precision_score(y_true, pred, average="macro", zero_division=0),
            "recall_macro": recall_score(y_true, pred, average="macro"),
            "macro_f1": f1_score(y_true, pred, average="macro"),
            "roc_auc_ovr": roc_auc_score(y_true, proba[:, [CLASSES.index(c) for c in sorted(CLASSES)]],
                                         multi_class="ovr", labels=sorted(CLASSES))}, pred


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "models"), exist_ok=True)
    data = pd.read_csv(os.path.join(HERE, "data", "climate_data.csv"))
    _, daily = monthly_table(pd.read_csv(os.path.join(HERE, "data", "weather_daily.csv")))
    days, static = month_sequences(daily, data)             # (rows, 31 days, 4 values), (rows, 7)
    y = data[TARGET].map(CLASSES.index).to_numpy()

    train_idx, test_idx = train_test_split(np.arange(len(data)), test_size=0.2, stratify=y, random_state=42)
    # The daily values are already on small fixed scales (see make_dataset.day_channels)
    y_test = data[TARGET].to_numpy()[test_idx]

    # Dummy baseline: always predict the most common training class
    most_common = np.bincount(y[train_idx]).argmax()
    dummy = np.zeros((len(test_idx), 3), dtype="float32")
    dummy[:, most_common] = 1
    results, preds = [], {}
    row, preds["Dummy (most frequent)"] = score("Dummy (most frequent)", y_test, dummy)
    results.append(row)

    nets = {}
    for name, size in MODELS.items():
        net = fit(ClimateCNN(days.shape[2], static.shape[1], **size), days[train_idx], static[train_idx], y[train_idx], epochs=EPOCHS)
        row, preds[name] = score(name, y_test, predict_proba(net, days[test_idx], static[test_idx]))
        results.append(row)
        nets[name] = net

    table = pd.DataFrame(results).round(3)
    table.to_csv(os.path.join(HERE, "results", "results.csv"), index=False)
    print(table.to_string(index=False))
    best = table[table["model"] != "Dummy (most frequent)"].sort_values("macro_f1", ascending=False).iloc[0]["model"]
    export_onnx(nets[best], days, static, os.path.join(HERE, "models", "best_model.onnx"))
    json.dump({"model": best, "classes": CLASSES},
              open(os.path.join(HERE, "models", "preprocess.json"), "w"), indent=1)
    print("Best model (macro-F1):", best)

    # Error analysis: which test rows did the best model get wrong, and why?
    test = data.iloc[test_idx].copy()
    test["predicted"] = preds[best]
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
