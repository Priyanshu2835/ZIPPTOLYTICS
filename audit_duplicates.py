
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

# Normalize timestamps:
# Z timestamps are UTC; timestamps without Z are already IST.
utc_mask = df["created_at"].str.endswith("Z", na=False)

df["created_ist"] = pd.NaT

df.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(
        df.loc[utc_mask, "created_at"],
        utc=True
    ).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
)

df.loc[~utc_mask, "created_ist"] = pd.to_datetime(
    df.loc[~utc_mask, "created_at"]
)

# Normalize city spellings for comparison
city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["city_clean"] = (
    df["city"].str.strip().str.lower().map(city_map)
)

# Inspect repeated order IDs
duplicates = df[df.duplicated("order_id", keep=False)].copy()

print("=" * 65)
print("DUPLICATE ORDER AUDIT")
print("=" * 65)

print("\nDuplicate order ID group sizes:")
print(duplicates.groupby("order_id").size().value_counts().sort_index())

# Fields that should match for two records of the same order
check_cols = [
    "customer_id", "store_id", "rider_id", "city_clean",
    "created_ist", "status", "gmv", "discount",
    "delivery_fee", "promised_minutes",
    "delivered_minutes", "is_test"
]

conflicts = (
    duplicates.groupby("order_id")[check_cols]
    .nunique(dropna=False)
)

conflicting_ids = conflicts[
    (conflicts > 1).any(axis=1)
]

print("\nDuplicate order IDs:", duplicates["order_id"].nunique())
print("Conflicting duplicate order IDs:", len(conflicting_ids))

if len(conflicting_ids):
    print("\nConflicting fields by order ID:")
    print(conflicts.loc[conflicting_ids.index].head(20).to_string())

print("\nExact duplicate raw rows:", df.duplicated().sum())

print("\nTimestamp conversion examples:")
print(
    df.loc[utc_mask, ["created_at", "created_ist"]]
    .head(5).to_string(index=False)
)

print("\nCity values not mapped:")
print(df.loc[df["city_clean"].isna(), "city"].value_counts())
