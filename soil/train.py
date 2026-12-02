"""
Step 4: Train the deep-learning model for CROP SUITABILITY (Suitable / Moderately suitable /
Not suitable): a small Transformer over the soil and weather values (see model.py).

We compare a Dummy baseline (always the most common class) with a 1-layer and a 2-layer Transformer.
Stratified 80/20 split, random_state=42. The best Transformer by macro-F1 is exported to ONNX.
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
from make_dataset import ECOCROP
from model import SoilTransformer, export_onnx, fit, predict_proba

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = "suitability"
CLASSES = ["Suitable", "Moderately suitable", "Not suitable"]
TEXTURES = ["light", "medium", "heavy"]
NUMBER_COLS = ["phh2o", "soc", "nitrogen", "sand", "silt", "clay", "cec", "rain_mm", "temp_c",
               "c_to_n", "aridity_index"]
SHOW_COLS = ["district", "year", "crop", "phh2o", "texture_class", "rain_mm", "temp_c"]   # in error table
MODELS = {"Transformer (1 attention layer)": {"layers": 1}, "Transformer (2 attention layers)": {"layers": 2}}
EPOCHS = 100   # passes over the training data


def one_hot(values, options):
    return np.array([[1.0 if v == o else 0.0 for o in options] for v in values], dtype="float32")


def static_inputs(table):
    """Crop and soil texture as 0/1 columns (the same order is used in predict.py)."""
    return np.hstack([one_hot(table["crop"], list(ECOCROP)), one_hot(table["texture_class"], TEXTURES)])


def near_threshold(row):
    """True if pH, rain or temperature is within 5% of one of the crop's ECOCROP range limits."""
    need = ECOCROP[row["crop"]]
    for value, limits in [(row["phh2o"], need["ph"]), (row["rain_mm"], need["rain"]), (row["temp_c"], need["temp"])]:
        if any(abs(value - limit) <= 0.05 * limit for limit in limits):
            return True
    return False


def reason(row):
    if row[TARGET] != row["rule_label"]:
        return f"noisy label (rule says {row['rule_label']})"
    return "near a class cut-off" if near_threshold(row) else "model mistake"


def score(name, y_true, proba):
    pred = np.array(CLASSES)[proba.argmax(axis=1)]
    ConfusionMatrixDisplay.from_predictions(y_true, pred, labels=CLASSES, cmap="YlOrBr")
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
    data = pd.read_csv(os.path.join(HERE, "data", "soil_data.csv"))
    numbers = data[NUMBER_COLS].to_numpy(dtype="float32")    # (rows, 11 values)
    static = static_inputs(data)
    y = data[TARGET].map(CLASSES.index).to_numpy()

    train_idx, test_idx = train_test_split(np.arange(len(data)), test_size=0.2, stratify=y, random_state=42)
    # Scale each value with the TRAINING mean and spread (no test data leaks in)
    mean = numbers[train_idx].mean(axis=0)
    std = numbers[train_idx].std(axis=0)
    numbers = ((numbers - mean) / std).astype("float32")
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
        net = fit(SoilTransformer(numbers.shape[1], static.shape[1], **size), numbers[train_idx], static[train_idx],
                  y[train_idx], epochs=EPOCHS)
        row, preds[name] = score(name, y_test, predict_proba(net, numbers[test_idx], static[test_idx]))
        results.append(row)
        nets[name] = net

    table = pd.DataFrame(results).round(3)
    table.to_csv(os.path.join(HERE, "results", "results.csv"), index=False)
    print(table.to_string(index=False))
    best = table[table["model"] != "Dummy (most frequent)"].sort_values("macro_f1", ascending=False).iloc[0]["model"]
    export_onnx(nets[best], numbers, static, os.path.join(HERE, "models", "best_model.onnx"))
    json.dump({"model": best, "classes": CLASSES, "number_cols": NUMBER_COLS, "textures": TEXTURES,
               "mean": mean.tolist(), "std": std.tolist()},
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
