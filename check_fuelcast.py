
from pathlib import Path
import pandas as pd

folder = Path("data/raw/fuel_consumption")

for file in folder.glob("*.parquet"):
    print("\n" + "=" * 50)
    print("FILE:", file.name)

    df = pd.read_parquet(file)

    print("\nDataset shape:", df.shape)
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.head())
