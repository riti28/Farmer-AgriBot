"""
Step 4: Train the deep-learning model for IRRIGATION NEED (Low / Medium / High): an LSTM
that reads the last 14 days of weather (see model.py).

We compare a Dummy baseline (always the most common class) with two LSTM sizes.
Stratified 80/20 split, random_state=42. The best LSTM by macro-F1 is exported to ONNX.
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
from make_dataset import CROPS, STAGES, add_daily_features, day_sequences
from model import WaterLSTM, export_onnx, fit, predict_proba

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = "irrigation_need"
CLASSES = ["Low", "Medium", "High"]
SHOW_COLS = ["district", "year", "week", "crop", "crop_stage", "rain_mm", "etc_mm"]   # in error table
MODELS = {"LSTM (16 memory cells)": {"hidden": 16}, "LSTM (32 memory cells)": {"hidden": 32}}


def one_hot(values, options):
    return np.array([[1.0 if v == o else 0.0 for o in options] for v in values], dtype="float32")


def static_inputs(table):
    """Crop and crop stage as 0/1 columns (the same order is used in predict.py)."""
    return np.hstack([one_hot(table["crop"], list(CROPS)), one_hot(table["crop_stage"], STAGES)])


def near_threshold(row):
    """True if the rule value is within 0.1 of a class cut-off (rain covers 25% or 75% of need)."""
    cover = min(1.0, 0.8 * row["rain_mm"] / row["etc_mm"])
    return abs(cover - 0.75) < 0.1 or abs(cover - 0.25) < 0.1


def reason(row):
    if row[TARGET] != row["rule_label"]:
        return f"noisy label (rule says {row['rule_label']})"
    return "near a class cut-off" if near_threshold(row) else "model mistake"


def score(name, y_true, proba):
    pred = np.array(CLASSES)[proba.argmax(axis=1)]
    ConfusionMatrixDisplay.from_predictions(y_true, pred, labels=CLASSES, cmap="Greens")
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
    data = pd.read_csv(os.path.join(HERE, "data", "water_data.csv"))
    daily = add_daily_features(pd.read_csv(os.path.join(HERE, "data", "weather_daily.csv")))
    days = day_sequences(daily, data)                       # (rows, 14 days, 8 values)
    static = static_inputs(data)
    y = data[TARGET].map(CLASSES.index).to_numpy()

    train_idx, test_idx = train_test_split(np.arange(len(data)), test_size=0.2, stratify=y, random_state=42)
    # Scale each daily weather value with the TRAINING mean and spread (no test data leaks in)
    mean = days[train_idx].mean(axis=(0, 1))
    std = days[train_idx].std(axis=(0, 1))
    days = ((days - mean) / std).astype("float32")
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
        net = fit(WaterLSTM(days.shape[2], static.shape[1], **size), days[train_idx], static[train_idx], y[train_idx])
        row, preds[name] = score(name, y_test, predict_proba(net, days[test_idx], static[test_idx]))
        results.append(row)
        nets[name] = net

    table = pd.DataFrame(results).round(3)
    table.to_csv(os.path.join(HERE, "results", "results.csv"), index=False)
    print(table.to_string(index=False))
    best = table[table["model"] != "Dummy (most frequent)"].sort_values("macro_f1", ascending=False).iloc[0]["model"]
    export_onnx(nets[best], days, static, os.path.join(HERE, "models", "best_model.onnx"))
    json.dump({"model": best, "classes": CLASSES, "day_mean": mean.tolist(), "day_std": std.tolist()},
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
