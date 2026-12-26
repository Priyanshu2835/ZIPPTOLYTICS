
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

delivered = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()

delivered_ids = set(delivered["order_id"])
refund_ids = set(refunds["order_id"])

print("=" * 65)
print("REFUND LINKAGE AUDIT")
print("=" * 65)

print("\nRefund records:", len(refunds))
print("Unique refund order IDs:", refunds["order_id"].nunique())

print("\nRefund IDs also found among delivered IDs:",
      len(refund_ids & delivered_ids))

print("Refund IDs without a delivered parent:",
      len(refund_ids - delivered_ids))

print("\nRefund records per order ID:")
print(refunds.groupby("order_id").size().value_counts().sort_index())

print("\nSample refund records:")
print(refunds.head(10).to_string(index=False))

print("\nSample delivered records:")
print(delivered.head(5).to_string(index=False))

print("\nRefund GMV summary:")
print(refunds["gmv"].describe())

print("\nTotal refund GMV (negative):", refunds["gmv"].sum())
print("Total refunded GMV (positive):", -refunds["gmv"].sum())

# Check whether refunds have any matching delivered parent
matched = refunds[refunds["order_id"].isin(delivered_ids)]

print("\nMatched refund records:", len(matched))
print("Matched unique order IDs:", matched["order_id"].nunique())
