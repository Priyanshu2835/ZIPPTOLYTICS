
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "zippto.db"

EXPECTED_COUNTS = {
    "clean_orders": 316981,
    "clean_refunds": 10005,
    "customers": 42000,
    "stores": 28,
    "riders": 240,
    "experiment_assignment": 42000,
    "cost_rider_by_hour": 24,
}

def verify_database():
    connection = sqlite3.connect(DB_PATH)

    try:
        print("=" * 60)
        print("ZIPPTOLYTICS DATABASE VALIDATION")
        print("=" * 60)

        # Check SQLite database integrity
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        print(f"\nIntegrity check: {integrity}")

        # Verify table row counts
        print("\nTABLE ROW COUNTS")
        print("-" * 45)

        all_passed = True

        for table, expected in EXPECTED_COUNTS.items():
            actual = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            passed = actual == expected
            all_passed = all_passed and passed

            status = "PASS" if passed else "FAIL"

            print(
                f"{table:25} "
                f"{actual:>10,} "
                f"Expected: {expected:>10,} "
                f"[{status}]"
            )

        print("\nDATABASE VALIDATION RESULT")

        if integrity == "ok" and all_passed:
            print("SUCCESS: All database checks passed.")
        else:
            print("FAILED: Please investigate the checks above.")

        # Preview a few order records
        print("\nSAMPLE ORDER RECORDS")

        rows = connection.execute("""
            SELECT order_id, city, gmv, hour_ist, is_night
            FROM clean_orders
            LIMIT 5
        """).fetchall()

        for row in rows:
            print(row)

    finally:
        connection.close()


if __name__ == "__main__":
    verify_database()
