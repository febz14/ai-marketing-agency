import json
import pandas as pd
import pytest
from src import db
from src.pipeline import ROOT, add_features, clean, load_data
from src.predict import predict


def test_clean_removes_duplicates_and_duration():
    df = clean(load_data())
    assert "duration" not in df.columns
    assert df.duplicated().sum() == 0
    assert set(df["y"].unique()) == {0, 1}


def test_features_replace_pdays():
    df = add_features(clean(load_data()))
    assert "pdays" not in df.columns
    assert "was_contacted_before" in df.columns


def test_prediction_is_probability():
    sample = pd.read_csv(ROOT / "data" / "sample" / "customers_sample.csv").head(20)
    p = predict(sample)
    assert len(p) == 20
    assert ((p >= 0) & (p <= 1)).all()


def test_saved_metrics_are_reasonable():
    m = json.load(open(ROOT / "models" / "metrics.json"))
    assert m["roc_auc"] > 0.75
    assert m["recall"] > 0.5


def test_password_hashing():
    stored = db.hash_pw("secret123")
    assert db.check_pw("secret123", stored)
    assert not db.check_pw("wrong", stored)
    assert "secret123" not in stored


def test_login_roles(monkeypatch):
    import os
    db.init_db()
    assert db.login("admin", os.getenv("ADMIN_PASSWORD")) == "admin"
    assert db.login("analyst", os.getenv("ANALYST_PASSWORD")) == "analyst"
    assert db.login("admin", "wrong") is None