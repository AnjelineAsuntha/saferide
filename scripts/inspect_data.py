import pandas as pd

df = pd.read_excel("data/india_district_crime_2014_2023_30k.csv.xlsx")
print("Shape:", df.shape)
print("Columns:", list(df.columns))
print("\nMissing values:\n", df.isnull().sum())
print("\nDuplicates:", df.duplicated().sum())
print("\nCrime types:\n", df["Crime_Type"].value_counts())
print("\nStates:\n", df["State"].value_counts().head(10))
print("\nDistricts:", df["District"].nunique())
print("\nYear range:", df["Year"].min(), "-", df["Year"].max())