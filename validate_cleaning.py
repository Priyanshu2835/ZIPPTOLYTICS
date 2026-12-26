
import pandas as pd
import json
from pathlib import Path

folder = Path("data/processed")

orders = pd.read_csv(folder / "clean_orders.csv")
refunds = pd.read_csv(folder / "clean_refunds.csv")

with open(folder / "data_quality_report.json") as f:
    report = json.load(f)

print("=" * 65)
print("CLEANED DATA VALIDATION")
print("=" * 65)

# 1. Record counts
print("\n1. RECORD COUNTS")
print("Clean orders:", len(orders))
print("Clean refunds:", len(refunds))

# 2. Unique order IDs
print("\n2. UNIQUE ID VALIDATION")
print("Duplicate delivered order IDs:",
      orders["order_id"].duplicated().sum())

print("Duplicate refund IDs:",
      refunds["order_id"].duplicated().sum())

# 3. Business rules
print("\n3. BUSINESS RULE VALIDATION")
print("Non-delivered orders:", (orders["status"] != "DELIVERED").sum())
print("Test orders:", orders["is_test"].sum())
print("Negative delivered GMV:", (orders["gmv"] < 0).sum())
print("Negative refund amounts:", (refunds["refunded_gmv"] < 0).sum())

# 4. Timestamp checks
print("\n4. TIMESTAMP VALIDATION")
orders["created_ist"] = pd.to_datetime(orders["created_ist"])

print("Earliest IST timestamp:", orders["created_ist"].min())
print("Latest IST timestamp:", orders["created_ist"].max())

print("Invalid hour values:",
      (~orders["hour_ist"].between(0, 23)).sum())

print("Night classification mismatches:",
      (orders["is_night"] != orders["hour_ist"].between(0, 3)).sum())

# 5. Refund linkage
print("\n5. REFUND LINKAGE VALIDATION")
print("Unmatched parent IDs:",
      (~refunds["parent_order_id"].isin(orders["order_id"])).sum())

print("Refund transactions with positive refunded GMV:",
      (refunds["refunded_gmv"] > 0).sum())

# 6. Financial reconciliation
refund_sum = refunds.groupby("parent_order_id")["refunded_gmv"].sum()

order_refund_sum = (
    orders.set_index("order_id")["refund_gmv"]
)

comparison = refund_sum.reindex(
    order_refund_sum.index
).fillna(0)

print("Refund total in refund file:",
      round(refunds["refunded_gmv"].sum(), 2))

print("Refund total linked to orders:",
      round(orders["refund_gmv"].sum(), 2))

print("Refund reconciliation difference:",
      round(
          refunds["refunded_gmv"].sum()
          - orders["refund_gmv"].sum(), 2
      ))

# 7. City validation
print("\n7. CITY VALIDATION")
print(orders["city"].value_counts())

# 8. Compare cleaning report
print("\n8. REPORT RECONCILIATION")
print("Report cleaned orders:",
      report["cleaned_delivered_orders"])
print("Actual cleaned orders:", len(orders))

print("\nVALIDATION COMPLETE")