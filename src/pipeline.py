import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
SEED = 42


def load_data():
    return pd.read_csv(ROOT / "data" / "raw" / "bank-additional-full.csv", sep=";")


def clean(df):
    df = df.drop(columns=["duration"])
    df = df.drop_duplicates()
    df["y"] = df["y"].map({"no": 0, "yes": 1})
    return df



def add_features(df):
    df = df.copy()
    df["was_contacted_before"] = (df["pdays"] != 999).astype(int)
    return df.drop(columns=["pdays"])


def build_model(X):
    text_cols = X.select_dtypes(exclude="number").columns
    num_cols = X.select_dtypes(include="number").columns
    prep = ColumnTransformer([
        ("text", OneHotEncoder(handle_unknown="ignore"), text_cols),
        ("num", StandardScaler(), num_cols)])
    rf = RandomForestClassifier(n_estimators=200, max_depth=10,
                                class_weight="balanced", random_state=SEED)
    return Pipeline([("prep", prep), ("model", rf)])


def train_and_evaluate():
    df = add_features(clean(load_data()))
    df.to_csv(ROOT / "data" / "processed" / "bank_features.csv", index=False)
    X, y = df.drop(columns=["y"]), df["y"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED)
    model = build_model(X)
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]
    metrics = {
        "accuracy": round(accuracy_score(y_test, pred), 3),
        "precision": round(precision_score(y_test, pred), 3),
        "recall": round(recall_score(y_test, pred), 3),
        "f1": round(f1_score(y_test, pred), 3),
        "roc_auc": round(roc_auc_score(y_test, proba), 3)}
    joblib.dump(model, ROOT / "models" / "model.joblib")
    json.dump(metrics, open(ROOT / "models" / "metrics.json", "w"), indent=2)
    X_test.assign(y=y_test).to_csv(ROOT / "data" / "processed" / "test_set.csv", index=False)
    return metrics


if __name__ == "__main__":
    print(train_and_evaluate())