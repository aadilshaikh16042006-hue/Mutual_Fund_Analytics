
import requests
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
MASTER_FILE = RAW_DIR / "01_fund_master.csv"

RAW_DIR.mkdir(parents=True, exist_ok=True)

SCHEMES = {
    "125497": "HDFC_Top_100",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip"
}

BASE_URL = "https://api.mfapi.in/mf/"

master = pd.read_csv(MASTER_FILE)
master["amfi_code"] = master["amfi_code"].astype(str)

for code, scheme_name in SCHEMES.items():

    print(f"\nChecking {scheme_name}...")

    expected = master.loc[
        master["amfi_code"] == code, "scheme_name"
    ]

    if expected.empty:
        print("REJECTED: AMFI code not found in Fund Master.")
        continue

    expected_name = expected.iloc[0].strip().lower()

    try:
        response = requests.get(
            f"{BASE_URL}{code}",
            timeout=30
        )
        response.raise_for_status()
        result = response.json()

        actual_name = result["meta"]["scheme_name"].strip().lower()

        print("Expected:", expected.iloc[0])
        print("API returned:", result["meta"]["scheme_name"])

        if actual_name != expected_name:
            print("REJECTED: Scheme name mismatch. File not saved.")
            continue

        nav_data = pd.DataFrame(result["data"])

        nav_data["amfi_code"] = code
        nav_data["date"] = pd.to_datetime(
            nav_data["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )
        nav_data["nav"] = pd.to_numeric(
            nav_data["nav"], errors="coerce"
        )

        nav_data = nav_data.dropna(subset=["date", "nav"])
        nav_data = nav_data[
            ["amfi_code", "date", "nav"]
        ].sort_values("date")

        output_file = RAW_DIR / f"live_nav_{scheme_name}.csv"
        nav_data.to_csv(output_file, index=False)

        print("ACCEPTED:", len(nav_data), "records saved.")

    except Exception as error:
        print(f"FAILED: {error}")

print("\nVALIDATION COMPLETED")
