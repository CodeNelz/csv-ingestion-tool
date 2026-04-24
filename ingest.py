"""
CSV Ingestion CLI Tool
Usage: python ingest.py --csv data.csv --table my_table --db mydb
"""

import argparse
import csv
import os
import psycopg2
from psycopg2.extras import execute_values

DB_DEFAULTS = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}


def infer_pg_type(value: str) -> str:
    try:
        int(value)
        return "INTEGER"
    except ValueError:
        pass
    try:
        float(value)
        return "FLOAT"
    except ValueError:
        pass
    return "TEXT"


def create_table(cur, table: str, headers: list, sample_row: list):
    col_defs = ", ".join(
        f'"{h}" {infer_pg_type(v)}' for h, v in zip(headers, sample_row)
    )
    cur.execute(f'CREATE TABLE IF NOT EXISTS "{table}" (id SERIAL PRIMARY KEY, {col_defs})')


def ingest(csv_path: str, table: str, dbname: str, batch_size: int = 500):
    conn = psycopg2.connect(**DB_DEFAULTS, dbname=dbname)
    conn.autocommit = False

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
        rows = list(reader)

    if not rows:
        print("CSV is empty.")
        return

    with conn.cursor() as cur:
        create_table(cur, table, headers, rows[0])

        col_names = ", ".join(f'"{h}"' for h in headers)
        total = 0
        for i in range(0, len(rows), batch_size):
            batch = [tuple(r) for r in rows[i:i + batch_size]]
            execute_values(cur, f'INSERT INTO "{table}" ({col_names}) VALUES %s', batch)
            total += len(batch)
            print(f"  Inserted {total}/{len(rows)} rows...")

    conn.commit()
    conn.close()
    print(f"Done. {total} rows loaded into '{table}'.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest CSV into PostgreSQL")
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    parser.add_argument("--table", required=True, help="Target table name")
    parser.add_argument("--db", required=True, help="PostgreSQL database name")
    parser.add_argument("--batch", type=int, default=500, help="Batch insert size (default: 500)")
    args = parser.parse_args()

    ingest(args.csv, args.table, args.db, args.batch)
