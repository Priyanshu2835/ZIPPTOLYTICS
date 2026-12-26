
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "zippto.db"
SQL_DIR = ROOT / "sql"


def run_sql(filename):
    sql_path = SQL_DIR / filename

    if not sql_path.exists():
        raise FileNotFoundError(sql_path)

    connection = sqlite3.connect(DB_PATH)

    try:
        sql = sql_path.read_text(encoding="utf-8")

        statements = [
            statement.strip()
            for statement in sql.split(";")
            if statement.strip()
        ]

        for number, statement in enumerate(statements, start=1):
            cursor = connection.execute(statement)

            if cursor.description:
                columns = [item[0] for item in cursor.description]
                rows = cursor.fetchall()

                print(f"\nQUERY {number}")
                print("-" * 55)
                print(" | ".join(columns))

                for row in rows:
                    print(" | ".join(str(value) for value in row))

        print("\nSQL EXECUTION COMPLETED")

    finally:
        connection.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m src.run_sql filename.sql")
    else:
        run_sql(sys.argv[1])
