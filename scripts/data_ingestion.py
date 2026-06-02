from pathlib import Path
import pandas as pd

raw_path = Path("data/raw")

for file in raw_path.glob("*.csv"):

    print("\n" + "="*50)
    print(file.name)

    df = pd.read_csv(file)

    print("Shape:")
    print(df.shape)

    print("\nColumns:")
    print(df.dtypes)

    print("\nHead:")
    print(df.head())