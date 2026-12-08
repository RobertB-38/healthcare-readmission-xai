"""Loading and encoding the patient-level dataset."""
import pandas as pd

CAT_COLS = ["gender", "race", "marital_status", "language", "insurance",
            "admission_type", "admission_location", "discharge_location"]
DROP_COLS = ["subject_id", "hadm_id", "tgt_bucket", "tgt_days", "visit_num", "split"]


def load_patient_data(path):
    """Load patient_first_visit.csv and return (df, feature_list, train_mask)."""
    df = pd.read_csv(path)
    features = [c for c in df.columns if c not in DROP_COLS]
    train_mask = (df["split"] == "train").values
    return df, features, train_mask


def encode_categoricals(df, features, train_mask, cat_cols=CAT_COLS):
    """Label-encode categoricals using only training rows; unseen -> -1."""
    X = df[features].copy()
    for c in cat_cols:
        mapping = {v: i for i, v in enumerate(sorted(X.loc[train_mask, c].astype(str).unique()))}
        X[c] = X[c].astype(str).map(mapping).fillna(-1).astype(int)
    return X
