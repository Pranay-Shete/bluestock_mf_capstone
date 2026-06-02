import requests
import pandas as pd
from pathlib import Path

output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

funds = {
    "hdfc_top100": 125497,
    "sbi_bluechip": 119551,
    "icici_bluechip": 120503,
    "nippon_large_cap": 118632,
    "axis_bluechip": 119092,
    "kotak_bluechip": 120841
}

for fund_name, scheme_code in funds.items():

    try:
        url = f"https://api.mfapi.in/mf/{scheme_code}"

        response = requests.get(url)
        response.raise_for_status()

        data = response.json()

        nav_df = pd.DataFrame(data["data"])

        output_file = output_dir / f"{fund_name}.csv"

        nav_df.to_csv(output_file, index=False)

        print(f"✓ Saved {fund_name}")

    except Exception as e:
        print(f"✗ Error fetching {fund_name}: {e}")