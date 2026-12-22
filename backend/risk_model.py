import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os
import sys
import warnings

warnings.filterwarnings("ignore")

sys.path.append(os.path.dirname(__file__))
from database import SessionLocal
from models import CrimeRecord

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "risk_model.pkl")


def risk_label(incident_count: int, night: int) -> str:
    score = incident_count + (5 if night else 0)
    if score >= 179:
        return "High"
    if score >= 68:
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

    df["district_name"] = df["district_name"].astype(str).str.strip().str.title()

    districts = sorted(df["district_name"].unique())
    district_map = {d: i for i, d in enumerate(districts)}
    df["district_code"] = df["district_name"].map(district_map)

    district_avg = (
        df.groupby("district_name")["incident_count"].mean().round(2).to_dict()
    )
    df["district_avg_count"] = df["district_name"].map(district_avg)

    day = df.copy()
    day["night"] = 0
    night = df.copy()
    night["night"] = 1
    df = pd.concat([day, night], ignore_index=True)

    df["risk"] = df.apply(
        lambda r: risk_label(r["incident_count"], r["night"]), axis=1
    )

    print("Class distribution:\n", df["risk"].value_counts())

    X = df[["district_code", "year", "night", "district_avg_count"]]
    y = df["risk"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)

    acc = accuracy_score(y_test, preds)
    print(f"Baseline accuracy: {acc:.2f}")
    print("\nClassification report:\n", classification_report(y_test, preds))

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(
            {
                "model": clf,
                "district_map": district_map,
                "district_avg": district_avg,
            },
            f,
        )
    print(f"Model saved to {MODEL_PATH}")
    return acc


def load_model():
    with open(MODEL_PATH, "rb") as f:
        bundle = pickle.load(f)
    return bundle["model"], bundle["district_map"], bundle["district_avg"]


def risk_recommendation(level: str) -> str:
    if level == "High":
        return (
            "High risk: share your trip with a trusted contact, "
            "prefer a verified cab or busier pickup point, and keep the silent alert ready."
        )
    if level == "Medium":
        return (
            "Medium risk: stay alert, share your trip with a contact, "
            "and avoid isolated pickup points."
        )
    return "Low risk: proceed normally, but keep the silent alert ready."


def predict_risk(district_name: str, hour: int):
    clf, district_map, district_avg = load_model()

    d = district_name.strip().title()
    code = district_map.get(d, -1)

    if code == -1:
        return (
            "Low",
            f"Unknown district {district_name}; defaulting to Low risk",
            risk_recommendation("Low"),
            0.0,
            0.0,
        )

    night = 1 if (hour >= 20 or hour <= 5) else 0
    avg_count = district_avg.get(d, 0)

    X = pd.DataFrame(
        [[code, 2023, night, avg_count]],
        columns=["district_code", "year", "night", "district_avg_count"],
    )

    # Model prediction
    model_label = str(clf.predict(X)[0])

# Keep displayed label consistent with the average-count rule
    score = avg_count + (5 if night else 0)
    if score >= 179:
        label = "High"
    elif score >= 68:
        label = "Medium"
    else:
        label = "Low"

# If you still want to log the model prediction separately, note it in the reason

    all_avgs = sorted(district_avg.values())
    if all_avgs:
        rank = sum(1 for v in all_avgs if v <= avg_count) / len(all_avgs) * 100
    else:
        rank = 0.0

    band = "top" if rank >= 66 else ("middle" if rank >= 33 else "lower")
    reason = (
        f"{label} risk: {d} has an average of {avg_count:.1f} reported "
        f"passenger-safety incidents per year in NCRB data "
        f"({band} {rank:.0f}th percentile), with a {'night' if night else 'day'} trip."
    )

    return str(label), reason, risk_recommendation(str(label)), avg_count, rank


if __name__ == "__main__":
    train_model()