
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "data" / "raw" / "orders.csv"
DB_FILE = ROOT / "data" / "processed" / "zippto.db"


def load_raw_orders():
    print("Loading original raw orders into SQLite...")

    df = pd.read_csv(RAW_FILE, low_memory=False)

    connection = sqlite3.connect(DB_FILE)

    try:
        df.to_sql(
            "raw_orders",
            connection,
            if_exists="replace",
            index=False,
            chunksize=10000
        )

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_raw_order_id
            ON raw_orders(order_id)
        """)

        connection.commit()

        count = connection.execute(
            "SELECT COUNT(*) FROM raw_orders"
        ).fetchone()[0]

        print(f"Raw rows loaded: {count:,}")
        print("Table created: raw_orders")

    finally:
        connection.close()


if __name__ == "__main__":
    load_raw_orders()
