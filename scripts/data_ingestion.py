from pathlib import Path
import pandas as pd

raw_path = Path("data/raw")

for file in sorted(raw_path.glob("*.csv")):
    df = pd.read_csv(file)

    print("\n" + "="*50)
    print(file.name)
    print("Shape:", df.shape)
    print(df.head())