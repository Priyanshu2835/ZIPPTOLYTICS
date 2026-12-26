
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("=" * 65)
print("1. ORDER STATUS DISTRIBUTION")
print("=" * 65)
print(df["status"].value_counts(dropna=False))

print("\n2. SOURCE SYSTEM DISTRIBUTION")
print(df["source_system"].value_counts(dropna=False))

print("\n3. SOURCE SYSTEM vs STATUS")
print(pd.crosstab(df["source_system"], df["status"]))

print("\n4. TIMESTAMP FORMATS")
print("Timestamps ending in Z:",
      df["created_at"].str.endswith("Z", na=False).sum())

print("\nSample UTC timestamps:")
print(df.loc[df["created_at"].str.endswith("Z", na=False),
             ["created_at", "source_system"]].head(5))

print("\nSample non-Z timestamps:")
print(df.loc[~df["created_at"].str.endswith("Z", na=False),
             ["created_at", "source_system"]].head(5))

print("\n5. ORDER ID DUPLICATES")
print("Rows with duplicated order_id:",
      df["order_id"].duplicated(keep=False).sum())

print("Number of duplicated order IDs:",
      df.loc[df["order_id"].duplicated(keep=False),
             "order_id"].nunique())

print("\nSample duplicated order IDs:")
duplicate_ids = df[df["order_id"].duplicated(keep=False)]
print(duplicate_ids.sort_values("order_id").head(10).to_string(index=False))

print("\n6. CITY SPELLINGS")
print(df["city"].value_counts(dropna=False).to_string())

print("\n7. REFUND RECORDS")
refunds = df[df["status"].str.upper() == "REFUNDED"]
print("Refund rows:", len(refunds))
print("Negative GMV refund rows:", (refunds["gmv"] < 0).sum())
print("Refund GMV total:", refunds["gmv"].sum())
print("Refund order IDs:", refunds["order_id"].nunique())

print("\n8. TEST ORDERS")
print(df["is_test"].value_counts(dropna=False))

print("\n9. DATE RANGE")
print("Earliest timestamp:", df["created_at"].min())
print("Latest timestamp:", df["created_at"].max())

print("\n10. DELIVERY STATUS CHECK")
print("Missing delivered_minutes by status:")
print(df.groupby("status")["delivered_minutes"].apply(
    lambda x: x.isna().sum()
))
