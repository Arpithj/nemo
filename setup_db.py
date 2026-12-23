import argparse
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

from app.db import DB_FILE, add_item, connect, create_tables

SAMPLE_FILE = Path(__file__).parent / "data" / "sample_items.csv"


def load_samples(con):
    with SAMPLE_FILE.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        day = date.today() - timedelta(days=int(row.pop("days_ago")))
        item_id, code = add_item(con, **row, happened_on=day.isoformat(), reported_on=day.isoformat())
    return len(rows), item_id, code


parser = argparse.ArgumentParser(description="Create the Nemo database.")
parser.add_argument("--sample", action="store_true", help="fill it with sample items")
parser.add_argument("--reset", action="store_true", help="delete the existing database first")
args = parser.parse_args()

if DB_FILE.exists() and not args.reset:
    sys.exit("nemo.db already exists. Use --reset to delete it and start again.")
DB_FILE.unlink(missing_ok=True)

con = connect(DB_FILE)
create_tables(con)
print("Created nemo.db")
if args.sample:
    count, item_id, code = load_samples(con)
    print(f"Added {count} sample items. The secret code for item {item_id} is {code}")
con.commit()
con.close()
