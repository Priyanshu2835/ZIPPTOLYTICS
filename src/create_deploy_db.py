
from pathlib import Path
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SOURCE_DB = PROJECT_ROOT / "data" / "processed" / "zippto.db"
DEPLOY_DB = PROJECT_ROOT / "data" / "processed" / "zippto_deploy.db"

if not SOURCE_DB.exists():
    raise FileNotFoundError(f"Source database not found: {SOURCE_DB}")

if DEPLOY_DB.exists():
    DEPLOY_DB.unlink()

# Read the original database and calculate its raw-data audit metrics.
with sqlite3.connect(SOURCE_DB) as source:
    raw_count = source.execute(
        "SELECT COUNT(*) FROM raw_orders"
    ).fetchone()[0]

    columns = [
        row[1]
        for row in source.execute("PRAGMA table_info(raw_orders)")
    ]

    quoted_columns = ", ".join(
        '"' + column.replace('"', '""') + '"'
        for column in columns
    )

    exact_duplicates = source.execute(
        f"""
        SELECT COALESCE(SUM(n - 1), 0)
        FROM (
            SELECT COUNT(*) AS n
            FROM raw_orders
            GROUP BY {quoted_columns}
            HAVING COUNT(*) > 1
        )
        """
    ).fetchone()[0]

    duplicate_order_rows = source.execute(
        """
        SELECT COALESCE(SUM(n - 1), 0)
        FROM (
            SELECT COUNT(*) AS n
            FROM raw_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1
        )
        """
    ).fetchone()[0]

    utc_rows = source.execute(
        """
        SELECT COUNT(*)
        FROM raw_orders
        WHERE TRIM(created_at) LIKE '%Z'
        """
    ).fetchone()[0]

    # Preserve the complete database in a separate deployment copy.
    with sqlite3.connect(DEPLOY_DB) as destination:
        source.backup(destination)

# Replace only the large raw table in the deployment copy.
with sqlite3.connect(DEPLOY_DB) as deploy:
    deploy.execute("DROP TABLE raw_orders")

    deploy.execute(
        """
        CREATE TABLE raw_audit_summary (
            raw_count INTEGER NOT NULL,
            exact_duplicate_rows INTEGER NOT NULL,
            duplicate_order_rows INTEGER NOT NULL,
            utc_timestamp_rows INTEGER NOT NULL
        )
        """
    )

    deploy.execute(
        """
        INSERT INTO raw_audit_summary VALUES (?, ?, ?, ?)
        """,
        (
            raw_count,
            exact_duplicates,
            duplicate_order_rows,
            utc_rows,
        ),
    )

    deploy.commit()
    deploy.execute("VACUUM")

print("DEPLOYMENT DATABASE CREATED")
print("--------------------------------")
print(f"Raw rows: {raw_count:,}")
print(f"Exact duplicate rows: {exact_duplicates:,}")
print(f"Repeated order-ID extra rows: {duplicate_order_rows:,}")
print(f"UTC timestamp rows: {utc_rows:,}")

print("\nDeployment database tables:")
for row in deploy.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
):
    print("-", row[0])

print(f"\nOriginal DB: {SOURCE_DB.stat().st_size / 1024**2:.2f} MB")
print(f"Deploy DB:   {DEPLOY_DB.stat().st_size / 1024**2:.2f} MB")
