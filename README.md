# CSV Ingestion Tool

CLI tool that auto-detects column types and bulk-loads any CSV into PostgreSQL.

## Setup
```bash
pip install -r requirements.txt
```

## Run
```bash
python ingest.py --csv data.csv --table my_table --db mydb
# with custom batch size
python ingest.py --csv data.csv --table my_table --db mydb --batch 1000
```

## Features
- Auto-infers column types (INTEGER, FLOAT, TEXT)
- Creates table automatically if it doesn't exist
- Batch inserts for performance
- Progress output per batch
