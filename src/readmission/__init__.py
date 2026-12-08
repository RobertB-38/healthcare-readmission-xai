"""Reusable pieces of the readmission pipeline.

Packages the data prep, model training and SHAP explanation that the notebooks
(NB13-15, NB_fairness, NB_patient_shap) otherwise repeat. Import from here rather
than copy-pasting cells.
"""
from .data import load_patient_data, encode_categoricals, CAT_COLS
from .model import train_window_model, evaluate
from .explain import tree_shap_values

__all__ = [
    "load_patient_data", "encode_categoricals", "CAT_COLS",
    "train_window_model", "evaluate", "tree_shap_values",
]
