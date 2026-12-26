
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

delivered = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()

# Remove -R suffix to identify the original order
refunds["parent_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

delivered_ids = set(delivered["order_id"])
parent_ids = set(refunds["parent_order_id"])

print("=" * 65)
print("REFUND PARENT VALIDATION")
print("=" * 65)

print("\nUnique refund IDs:", refunds["order_id"].nunique())
print("Unique parent order IDs:", len(parent_ids))

print("\nRefund parents found in delivered orders:",
      len(parent_ids & delivered_ids))

print("Refund parents not found:",
      len(parent_ids - delivered_ids))

print("\nRefund records per refund ID:")
print(refunds.groupby("order_id").size().value_counts().sort_index())

# Normalize timestamps to compare repeated refund records
utc_mask = refunds["created_at"].str.endswith("Z", na=False)

refunds["created_ist"] = pd.NaT

refunds.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(refunds.loc[utc_mask, "created_at"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

refunds.loc[~utc_mask, "created_ist"] = pd.to_datetime(
    refunds.loc[~utc_mask, "created_at"]
)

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

refunds["city_clean"] = (
    refunds["city"].str.strip().str.lower().map(city_map)
)

check_cols = [
    "customer_id", "store_id", "rider_id", "city_clean",
    "created_ist", "gmv", "is_test"
]

conflicts = (
    refunds.groupby("order_id")[check_cols]
    .nunique(dropna=False)
)

conflicting_ids = conflicts[(conflicts > 1).any(axis=1)]

print("\nConflicting duplicate refund IDs:", len(conflicting_ids))

if len(conflicting_ids):
    print(conflicts.loc[conflicting_ids.index].head(10))

print("\nSample parent links:")
print(
    refunds[["order_id", "parent_order_id", "gmv"]]
    .head(10).to_string(index=False)
)
