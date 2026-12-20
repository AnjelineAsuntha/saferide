import pandas as pd
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "backend"))
from database import SessionLocal, engine
from models import CrimeRecord, Base

Base.metadata.create_all(bind=engine)

# Only incidents relevant to auto/cab passenger safety
RELEVANT_CRIMES = {
    "Robbery", "Kidnapping", "Assault", "Rape",
    "Dowry Deaths", "Theft", "Murder"
}


def ingest(path: str):
    # Support both .xlsx and .csv
    if path.endswith(".xlsx"):
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)

    print(f"Loaded {len(df)} rows")
    print("Columns:", list(df.columns))

    # Normalize column names (dataset uses Title_Case with underscores)
    df.columns = [c.strip() for c in df.columns]

    # Filter to relevant crime types
    df["Crime_Type"] = df["Crime_Type"].astype(str).str.strip().str.title()
    df = df[df["Crime_Type"].isin(RELEVANT_CRIMES)]
    print(f"After crime-type filter: {len(df)} rows")

    # Clean
    df["District"] = df["District"].astype(str).str.strip().str.title()
    df["Cases_Reported"] = pd.to_numeric(df["Cases_Reported"], errors="coerce").fillna(0).astype(int)

    # Aggregate: total relevant incidents per district/year
    agg = df.groupby(["District", "Year"], as_index=False)["Cases_Reported"].sum()
    agg = agg.rename(columns={"District": "district_name", "Year": "year", "Cases_Reported": "incident_count"})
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
                    hour=None,               # unknown hour → NULL
                    incident_count=int(row["incident_count"]),
                )
            )
            inserted += 1
    db.commit()
    db.close()
    print(f"Inserted {inserted} new crime records.")


if __name__ == "__main__":
    ingest("data/india_district_crime_2014_2023_30k.csv.xlsx")