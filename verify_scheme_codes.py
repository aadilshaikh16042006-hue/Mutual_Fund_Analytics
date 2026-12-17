
import requests
import pandas as pd

URL = "https://api.mfapi.in/mf"

all_schemes = []
offset = 0
limit = 1000

print("Downloading complete MFAPI scheme list...")

while True:
    response = requests.get(
        URL,
        params={"limit": limit, "offset": offset},
        timeout=30
    )
    response.raise_for_status()

    batch = response.json()

    if not batch:
        break

    all_schemes.extend(batch)
    print("Downloaded:", len(all_schemes))

    if len(batch) < limit:
        break

    offset += limit

df = pd.DataFrame(all_schemes)

print("\nTotal schemes:", len(df))

keywords = [
    "hdfc top 100",
    "sbi bluechip",
    "icici prudential large cap",
    "nippon india large cap",
    "axis bluechip",
    "kotak bluechip"
]

for keyword in keywords:
    print("\n" + "=" * 80)
    print("SEARCH:", keyword.upper())
    print("=" * 80)

    matches = df[
        df["schemeName"].str.contains(
            keyword,
            case=False,
            na=False,
            regex=False
        )
    ]

    if matches.empty:
        print("No exact-name matches found.")
    else:
        print(matches.to_string(index=False))

df.to_csv(
    "data/processed/mfapi_scheme_master.csv",
    index=False
)

print("\nScheme master saved successfully.")
