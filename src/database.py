
from pathlib import Path
import sqlite3
import pandas as pd

# Project directories
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

DB_PATH = PROCESSED / "zippto.db"

# CSV files and their SQLite table names
TABLES = {
    PROCESSED / "clean_orders.csv": "clean_orders",
    PROCESSED / "clean_refunds.csv": "clean_refunds",
    RAW / "customers.csv": "customers",
    RAW / "stores.csv": "stores",
    RAW / "riders.csv": "riders",
    RAW / "experiment_assignment.csv": "experiment_assignment",
    RAW / "cost_rider_by_hour.csv": "cost_rider_by_hour",
}


def create_database():
    PROCESSED.mkdir(parents=True, exist_ok=True)

    # Rebuild database from verified source files
    if DB_PATH.exists():
        DB_PATH.unlink()

    connection = sqlite3.connect(DB_PATH)

    try:
        print("=" * 60)
        print("ZIPPTOLYTICS DATABASE CREATION")
        print("=" * 60)

        for csv_path, table_name in TABLES.items():

            if not csv_path.exists():
                raise FileNotFoundError(
                    f"Missing source file: {csv_path}"
                )

            print(f"\nLoading: {table_name}")

            df = pd.read_csv(csv_path, low_memory=False)

            df.to_sql(
                table_name,
                connection,
                if_exists="replace",
                index=False,
                chunksize=10000
            )

            print(f"Rows loaded: {len(df):,}")
            print(f"Columns: {len(df.columns)}")

        # Add indexes to speed up SQL analysis
        indexes = [
            "CREATE INDEX idx_orders_id ON clean_orders(order_id)",
            "CREATE INDEX idx_orders_date ON clean_orders(created_ist)",
            "CREATE INDEX idx_orders_city ON clean_orders(city)",
            "CREATE INDEX idx_orders_customer ON clean_orders(customer_id)",
            "CREATE INDEX idx_orders_store ON clean_orders(store_id)",
            "CREATE INDEX idx_refunds_parent ON clean_refunds(parent_order_id)",
            "CREATE INDEX idx_assignment_customer ON experiment_assignment(customer_id)",
            "CREATE INDEX idx_stores_id ON stores(store_id)"
        ]

        for statement in indexes:
            connection.execute(statement)

        connection.commit()

        print("\n" + "=" * 60)
        print("DATABASE CREATED SUCCESSFULLY")
        print("=" * 60)
        print(f"Database: {DB_PATH}")

        # Verify all tables
        result = pd.read_sql_query(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' ORDER BY name",
            connection
        )

        print("\nDATABASE TABLES:")
        print(result.to_string(index=False))

    finally:
        connection.close()


if __name__ == "__main__":
    create_database()
