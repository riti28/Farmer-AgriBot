"""
Helper for the integrated app (app.py) and mcp_server.py in the repo root.

Every module folder (ipm/, soil/, water/, climate/) uses the same file names: predict.py,
fetch_data.py, make_dataset.py ... Python remembers imported modules by NAME, so importing
soil/predict.py and then water/predict.py would give the soil one twice.
load_module() clears those names before and after each import to keep the folders apart.
"""
import importlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAME_NAMES = ["fetch_data", "make_dataset", "predict", "rag", "app", "eda", "train"]


def load_module(folder, name):
    """Import <folder>/<name>.py (and whatever it imports from its own folder)."""
    path = os.path.join(ROOT, folder)
    for n in SAME_NAMES:
        sys.modules.pop(n, None)
    sys.path.insert(0, path)
    try:
        module = importlib.import_module(name)
    finally:
        sys.path.remove(path)
        for n in SAME_NAMES:
            sys.modules.pop(n, None)
    return module


def fresh_import(folder, names):
    """Import names (in this order) from folder, e.g. ["fetch_data", "make_dataset", "predict"].
    Streamlit Cloud keeps already-imported modules in memory after a git push, so if any .py, .onnx
    or .json file of the folder changed (or the cached module is from another folder), we drop the
    old modules first and import them again."""
    files = [os.path.join(d, f) for d in (folder, os.path.join(folder, "models")) if os.path.isdir(d)
             for f in os.listdir(d) if f.endswith((".py", ".onnx", ".json"))]
    version = max(os.path.getmtime(f) for f in files)
    last = sys.modules.get(names[-1])
    if (last is None or getattr(last, "agribot_version", None) != version
            or not os.path.abspath(getattr(last, "__file__", "")).startswith(os.path.abspath(folder))):
        for n in names:
            sys.modules.pop(n, None)
    modules = [importlib.import_module(n) for n in names]
    modules[-1].agribot_version = version
    return modules[-1]
