
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

# Find all CSV files
csv_files = sorted(RAW_DIR.glob("*.csv"))

print("=" * 70)
print("MUTUAL FUND ANALYTICS - DATA INGESTION")
print("=" * 70)

if len(csv_files) != 10:
    print(f"WARNING: Expected 10 CSV files, found {len(csv_files)}")

for file in csv_files:
    print("\n" + "=" * 70)
    print(f"DATASET: {file.name}")
    print("=" * 70)

    try:
        df = pd.read_csv(file)

        print("\nSHAPE:")
        print(df.shape)

        print("\nDATA TYPES:")
        print(df.dtypes)

        print("\nFIRST 5 ROWS:")
        print(df.head())

        print("\nMISSING VALUES:")
        print(df.isnull().sum())

    except Exception as e:
        print(f"ERROR: {e}")

print("\n" + "=" * 70)
print("DATASET INSPECTION COMPLETED")
print("=" * 70)
