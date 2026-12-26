
from pathlib import Path
import pandas as pd
import json

DATA_DIR = Path("data/raw")

print("=" * 70)
print("ZIPPTOLYTICS - DATASET INSPECTION")
print("=" * 70)

# Inspect every CSV file
for file in DATA_DIR.glob("*.csv"):
    print(f"\n\n{'=' * 70}")
    print(f"FILE: {file.name}")
    print("=" * 70)

    df = pd.read_csv(file)

    print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes.to_string())

    print("\nMissing values:")
    print(df.isnull().sum().to_string())

    print(f"\nExact duplicate rows: {df.duplicated().sum():,}")

    print("\nFirst 3 records:")
    print(df.head(3).to_string(index=False))

    # Display sample values from timestamp/date columns
    date_cols = [
        col for col in df.columns
        if "date" in col.lower() or "time" in col.lower()
    ]

    for col in date_cols:
        print(f"\nSample values in {col}:")
        print(df[col].dropna().head(5).tolist())


# Inspect JSON cost assumptions
cost_file = DATA_DIR / "cost_sheet.json"

print("\n\n" + "=" * 70)
print("COST SHEET")
print("=" * 70)

with open(cost_file, "r", encoding="utf-8") as f:
    cost_data = json.load(f)

print(json.dumps(cost_data, indent=4))


# Display competition README and questions
for filename in ["README.md", "questions.md"]:
    file = DATA_DIR / filename

    print(f"\n\n{'=' * 70}")
    print(filename.upper())
    print("=" * 70)

    print(file.read_text(encoding="utf-8"))
