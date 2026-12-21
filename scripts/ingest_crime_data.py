import pandas as pd
import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(BASE_DIR, "backend"))

from database import SessionLocal, engine
from models import CrimeRecord, Base

Base.metadata.create_all(bind=engine)

PASSENGER_CRIME_COLUMNS = [
    "murder",
    "assault_on_women",
    "sex_hrrsmt_pub_trnsprt_sys",
    "kidnapping_for_ransom",
    "other_kidnp_abduc",
    "robbery",
    "dacoity",
]


def ingest(path: str):
    df = pd.read_csv(path, low_memory=False)
    print(f"Loaded {len(df)} rows")

    crime_cols = [c for c in PASSENGER_CRIME_COLUMNS if c in df.columns]
    missing = set(PASSENGER_CRIME_COLUMNS) - set(crime_cols)
    if missing:
        print(f"Warning: columns not found: {missing}")
    print(f"Using {len(crime_cols)} crime columns")

    df["district_name"] = df["district_name"].astype(str).str.strip().str.title()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)

    for c in crime_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    df["incident_count"] = df[crime_cols].sum(axis=1)

    agg = (
        df.groupby(["district_name", "year"], as_index=False)["incident_count"]
        .sum()
    )
    agg["incident_count"] = agg["incident_count"].astype(int)
    print(f"Aggregated to {len(agg)} district-year rows")

    db = SessionLocal()
    inserted = 0
    for _, row in agg.iterrows():
        exists = (
            db.query(CrimeRecord)
            .filter_by(
                district_name=row["district_name"],
                year=int(row["year"]),
                hour=None,
            )
            .first()
        )
        if not exists:
            db.add(
                CrimeRecord(
                    district_name=row["district_name"],
                    year=int(row["year"]),
                    hour=None,
                    incident_count=int(row["incident_count"]),
                )
            )
            inserted += 1
    db.commit()
    db.close()
    print(f"Inserted {inserted} new crime records.")


if __name__ == "__main__":
    data_path = os.path.join(BASE_DIR, "data", "districtwise-ipc-crimes-2017-onwards.csv")
    ingest(data_path)