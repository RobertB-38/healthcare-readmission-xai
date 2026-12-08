"""Readmission explainability dashboard.

Run from the repo root:
    streamlit run dashboard/app.py

Shows, in one place: model performance, a per-patient prediction with its SHAP
explanation, the explanation-trust scorecard, and the fairness audit. Reuses the
src/readmission package so it matches the notebooks exactly.
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from readmission import (load_patient_data, encode_categoricals,
                         train_window_model, tree_shap_values)

st.set_page_config(page_title="Readmission XAI dashboard", layout="wide")


@st.cache_resource
def load_everything():
    df, features, train_mask = load_patient_data(REPO / "data/processed/patient_first_visit.csv")
    X = encode_categoricals(df, features, train_mask)
    y = (df["tgt_days"] <= 30).fillna(False).astype(int).values
    clf = train_window_model(X, y, train_mask)
    return df, X, features, train_mask, y, clf


df, X, features, train_mask, y, clf = load_everything()
test_idx = np.where(~train_mask)[0]

page = st.sidebar.radio("View", ["Overview", "Explain a patient", "Explanation trust", "Fairness"])

if page == "Overview":
    st.title("30/60/90-day readmission — results")
    st.caption("Structured-data models peak around 0.70 AUROC (a data ceiling). "
               "Visit-level scores higher; patient-level is leakage-free.")
    for label, path in [("Patient-level, per-window scores", "notebooks/14_patient_models/14b_window_scores.csv"),
                        ("Visit-level baseline scores", "notebooks/16_visit_baseline_metrics/visit_baseline_scores.csv")]:
        p = REPO / path
        if p.exists():
            st.subheader(label)
            st.dataframe(pd.read_csv(p))

elif page == "Explain a patient":
    st.title("Explain a single prediction")
    i = st.number_input("Test-patient row", min_value=0, max_value=len(test_idx) - 1, value=0, step=1)
    row = X.iloc[[test_idx[i]]]
    proba = float(clf.predict_proba(row)[0, 1])
    st.metric("Predicted 30-day return risk", f"{proba:.1%}")
    sv = tree_shap_values(clf, row, features)[0]
    contrib = pd.Series(sv, index=features).sort_values(key=abs).tail(12)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(contrib.index, contrib.values,
            color=["#c44e52" if v > 0 else "#4c72b0" for v in contrib.values])
    ax.axvline(0, color="#888", linewidth=0.8)
    ax.set_xlabel("SHAP value  (>0 pushes toward return)")
    st.pyplot(fig)

elif page == "Explanation trust":
    st.title("Which explanation can you trust?")
    p = REPO / "results/NB11/scorecard_all_horizons.csv"
    if p.exists():
        st.dataframe(pd.read_csv(p))
    img = REPO / "results/NB11/fig_trust_scorecard.png"
    if img.exists():
        st.image(str(img))
    st.info("TreeSHAP/KernelSHAP are faithful (trust ~0.9); LIME is not (~0.37).")

elif page == "Fairness":
    st.title("Fairness audit by race group")
    p = REPO / "notebooks/18_fairness_audit/fairness_by_race.csv"
    if p.exists():
        st.dataframe(pd.read_csv(p))
    img = REPO / "notebooks/18_fairness_audit/fairness_fnr_recall.png"
    if img.exists():
        st.image(str(img))
    st.info("Removing race barely changes AUROC (+0.006), but the model misses more "
            "at-risk Black/Hispanic patients (higher false-negative rate).")
