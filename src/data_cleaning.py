
from pathlib import Path
import json
import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

PROCESSED.mkdir(parents=True, exist_ok=True)

CITY_MAP = {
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


# --------------------------------------------------
# 2. LOAD RAW DATA
# --------------------------------------------------

def load_orders():
    return pd.read_csv(RAW / "orders.csv")


# --------------------------------------------------
# 3. STANDARDIZE TIMESTAMPS
# --------------------------------------------------

def convert_to_ist(df):
    df = df.copy()

    utc_mask = df["created_at"].str.endswith("Z", na=False)

    df["created_ist"] = pd.NaT

    df.loc[utc_mask, "created_ist"] = (
        pd.to_datetime(
            df.loc[utc_mask, "created_at"],
            utc=True
        )
        .dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )

    df.loc[~utc_mask, "created_ist"] = pd.to_datetime(
        df.loc[~utc_mask, "created_at"],
        errors="raise"
    )

    return df, int(utc_mask.sum())


# --------------------------------------------------
# 4. STANDARDIZE CITY NAMES
# --------------------------------------------------

def standardize_cities(df):
    df = df.copy()

    df["city"] = (
        df["city"]
        .str.strip()
        .str.lower()
        .map(CITY_MAP)
    )

    if df["city"].isna().any():
        raise ValueError("Unmapped city names found!")

    return df


# --------------------------------------------------
# 5. CLEAN DELIVERED ORDERS AND REFUNDS
# --------------------------------------------------

def clean_data():

    raw = load_orders()

    raw_rows = len(raw)
    exact_duplicates = int(raw.duplicated().sum())

    # Convert timestamps before comparing duplicate records
    raw, utc_rows = convert_to_ist(raw)

    # Normalize city spellings
    raw = standardize_cities(raw)

    # Normalize status values
    raw["status"] = raw["status"].str.strip().str.upper()

    # Exclude test records
    non_test = raw[raw["is_test"] == False].copy()

    # Separate delivered orders and refunds
    delivered_raw = non_test[
        non_test["status"] == "DELIVERED"
    ].copy()

    refunds_raw = non_test[
        non_test["status"] == "REFUNDED"
    ].copy()

    # Prefer app records when duplicate source records
    # represent the same order. Their business fields
    # have already been validated as identical.
    delivered_raw["source_priority"] = (
        delivered_raw["source_system"].map(
            {"app": 0, "legacy_pos": 1}
        ).fillna(2)
    )

    delivered_raw = delivered_raw.sort_values(
        ["order_id", "source_priority"]
    )

    delivered = delivered_raw.drop_duplicates(
        subset="order_id",
        keep="first"
    ).copy()

    delivered = delivered.drop(columns=["source_priority"])

    # Deduplicate refund transactions independently
    refunds_raw = refunds_raw.sort_values(
        ["order_id", "source_system"]
    )

    refunds = refunds_raw.drop_duplicates(
        subset="order_id",
        keep="first"
    ).copy()

    # Recover the parent delivered order ID
    refunds["parent_order_id"] = (
        refunds["order_id"].str.replace(
            r"-R$", "", regex=True
        )
    )

    # Link refund to its delivered order
    parent_columns = [
        "order_id", "customer_id", "store_id",
        "city", "created_ist"
    ]

    parent_data = delivered[parent_columns].rename(
        columns={
            "order_id": "parent_order_id",
            "city": "order_city",
            "created_ist": "order_created_ist"
        }
    )

    refunds = refunds.merge(
        parent_data,
        on="parent_order_id",
        how="left",
        validate="many_to_one"
    )

    if refunds["order_created_ist"].isna().any():
        raise ValueError("Some refunds have no delivered parent!")

    # Store refunded GMV as a positive amount
    refunds["refunded_gmv"] = -refunds["gmv"]

    # Calculate order-level refund amount
    refund_totals = (
        refunds.groupby("parent_order_id")["refunded_gmv"]
        .sum()
        .rename("refund_gmv")
        .reset_index()
    )

    delivered = delivered.merge(
        refund_totals,
        left_on="order_id",
        right_on="parent_order_id",
        how="left",
        validate="one_to_one"
    )

    delivered["refund_gmv"] = (
        delivered["refund_gmv"].fillna(0.0)
    )

    delivered = delivered.drop(
        columns=["parent_order_id"],
        errors="ignore"
    )

    # Derive analytical time fields
    delivered["hour_ist"] = (
        delivered["created_ist"].dt.hour
    )

    delivered["order_date"] = (
        delivered["created_ist"].dt.date.astype(str)
    )

    delivered["is_night"] = (
        delivered["hour_ist"].between(0, 3)
    )

    refunds["refund_hour_ist"] = (
        refunds["order_created_ist"].dt.hour
    )

    refunds["is_night"] = (
        refunds["refund_hour_ist"].between(0, 3)
    )

    # Sort output consistently
    delivered = delivered.sort_values(
        "created_ist"
    ).reset_index(drop=True)

    refunds = refunds.sort_values(
        "order_created_ist"
    ).reset_index(drop=True)

    # --------------------------------------------------
    # 6. DATA QUALITY SUMMARY
    # --------------------------------------------------

    summary = {
        "raw_rows": int(raw_rows),
        "exact_duplicate_raw_rows": int(exact_duplicates),
        "utc_timestamp_rows": int(utc_rows),
        "test_rows": int(raw["is_test"].sum()),
        "delivered_rows_before_deduplication": int(
            len(delivered_raw)
        ),
        "delivered_duplicate_rows_removed": int(
            len(delivered_raw) - len(delivered)
        ),
        "cleaned_delivered_orders": int(len(delivered)),
        "refund_rows_before_deduplication": int(
            len(refunds_raw)
        ),
        "refund_duplicate_rows_removed": int(
            len(refunds_raw) - len(refunds)
        ),
        "cleaned_refund_transactions": int(len(refunds)),
        "unmatched_refunds": int(
            refunds["order_created_ist"].isna().sum()
        ),
        "cities": sorted(delivered["city"].unique().tolist())
    }

    # --------------------------------------------------
    # 7. EXPORT CLEANED DATA
    # --------------------------------------------------

    delivered.to_csv(
        PROCESSED / "clean_orders.csv",
        index=False
    )

    refunds.to_csv(
        PROCESSED / "clean_refunds.csv",
        index=False
    )

    with open(
        PROCESSED / "data_quality_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(summary, file, indent=4)

    print("\n" + "=" * 65)
    print("ZIPPTOLYTICS DATA CLEANING COMPLETED")
    print("=" * 65)

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nOutput files:")
    print(PROCESSED / "clean_orders.csv")
    print(PROCESSED / "clean_refunds.csv")
    print(PROCESSED / "data_quality_report.json")


if __name__ == "__main__":
    clean_data()
