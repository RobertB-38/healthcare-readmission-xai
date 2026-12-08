"""Exact TreeSHAP via XGBoost's native pred_contribs (no shap library needed)."""
import numpy as np
from xgboost import DMatrix


def tree_shap_values(clf, X, features):
    """Return the (n_rows, n_features) SHAP matrix, bias column dropped."""
    contribs = clf.get_booster().predict(
        DMatrix(X, feature_names=features), pred_contribs=True)
    return contribs[:, :-1]
