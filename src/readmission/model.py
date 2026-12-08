"""Training and scoring the within-window readmission models."""
import numpy as np
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score)
from xgboost import XGBClassifier


def _new_model(seed=42):
    return XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1,
                         subsample=0.8, colsample_bytree=0.8, eval_metric="logloss",
                         tree_method="hist", random_state=seed, n_jobs=4)


def train_window_model(X, y, train_mask, seed=42):
    """Fit an XGBoost model with balanced class weights on the training rows."""
    clf = _new_model(seed)
    clf.fit(X[train_mask], y[train_mask],
            sample_weight=compute_sample_weight("balanced", y[train_mask]))
    return clf


def evaluate(clf, X, y, test_mask, threshold=0.5):
    """Return the full metric suite on the test rows."""
    proba = clf.predict_proba(X[test_mask])[:, 1]
    pred = (proba >= threshold).astype(int)
    yte = y[test_mask]
    return {
        "accuracy": round(accuracy_score(yte, pred), 3),
        "precision": round(precision_score(yte, pred, zero_division=0), 3),
        "recall": round(recall_score(yte, pred, zero_division=0), 3),
        "f1": round(f1_score(yte, pred, zero_division=0), 3),
        "auroc": round(roc_auc_score(yte, proba), 3),
    }
