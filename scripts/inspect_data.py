import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(BASE_DIR, "data", "districtwise-ipc-crimes-2017-onwards.csv")
df = pd.read_csv(path, low_memory=False)

print("Shape:", df.shape)
print("Columns:", list(df.columns))
print("\nMissing values total:", df.isnull().sum().sum())
print("Duplicates:", df.duplicated().sum())
print("\nDistricts:", df["district_name"].nunique())
print("States:", df["state_name"].nunique())
print("Year range:", df["year"].min(), "-", df["year"].max())