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
