from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
_model = None


def get_model():
    global _model
    if _model is None:
        _model = joblib.load(ROOT / "models" / "model.joblib")
    return _model


def predict(df):
    """df holds the raw customer columns (with pdays, without duration and y)."""
    df = df.copy()
    df["was_contacted_before"] = (df["pdays"] != 999).astype(int)
    df = df.drop(columns=["pdays"])
    return get_model().predict_proba(df)[:, 1]