import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pickle
import os
import sys

sys.path.append(os.path.dirname(__file__))
from database import SessionLocal
from models import CrimeRecord

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "risk_model.pkl")


def risk_label(incident_count: int, night: int) -> str:
    score = incident_count + (5 if night else 0)
    if score >= 30:
        return "High"
    if score >= 12:
        return "Medium"
    return "Low"


def train_model():
    db = SessionLocal()
    rows = db.query(CrimeRecord).all()
    db.close()
    if not rows:
        raise RuntimeError("No crime records found. Run ingestion first.")

    df = pd.DataFrame([
        {
            "district_name": r.district_name,
            "year": r.year,
            "incident_count": r.incident_count,
        }
        for r in rows
    ])

    districts = sorted(df["district_name"].unique())
    district_map = {d: i for i, d in enumerate(districts)}
    df["district_code"] = df["district_name"].map(district_map)

    day = df.copy()
    day["night"] = 0
    night = df.copy()
    night["night"] = 1
    df = pd.concat([day, night], ignore_index=True)
    df["risk"] = df.apply(lambda r: risk_label(r["incident_count"], r["night"]), axis=1)

    X = df[["district_code", "year", "night"]]
    y = df["risk"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42
    )
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    acc = accuracy_score(y_test, clf.predict(X_test))
    print(f"Baseline accuracy: {acc:.2f}")

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump({"model": clf, "district_map": district_map}, f)
    print(f"Model saved to {MODEL_PATH}")
    return acc


def load_model():
    with open(MODEL_PATH, "rb") as f:
        bundle = pickle.load(f)
    return bundle["model"], bundle["district_map"]


def predict_risk(district_name: str, hour: int):
    clf, district_map = load_model()
    d = district_name.strip().title()
    code = district_map.get(d, -1)
    night = 1 if (hour >= 20 or hour <= 5) else 0
    X = np.array([[code, 2023, night]])
    label = clf.predict(X)[0]
    reason = f"{label} risk: historical incidents in {district_name} with {'night' if night else 'day'} trip"
    return str(label), reason


if __name__ == "__main__":
    train_model()