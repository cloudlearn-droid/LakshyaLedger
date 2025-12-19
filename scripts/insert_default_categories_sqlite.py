# scripts/insert_default_categories_sqlite.py
# Inserts combined "Parent – Sub" categories directly via sqlite3 (no db package needed)

import os
import sqlite3
import sys
CURRENT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(CURRENT, ".."))
DATA_DIR = os.path.join(ROOT, "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "expense.db")

DEFAULT = [
    ("Housing", "Rent / Mortgage"),
    ("Housing", "Maintenance"),
    ("Housing", "Utilities (Electricity, Water, Gas)"),
    ("Transportation", "Fuel"),
    ("Transportation", "Public Transport"),
    ("Transportation", "Vehicle Maintenance"),
    ("Transportation", "Parking / Toll"),
    ("Transportation", "Taxi / Ride-hailing"),
    ("Food & Dining", "Groceries"),
    ("Food & Dining", "Restaurants"),
    ("Food & Dining", "Cafes & Snacks"),
    ("Food & Dining", "Food Delivery"),
    # ... add all others similarly
]

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# ensure categories table exists (legacy schema)
cur.execute("""
CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    type TEXT
)
""")

inserted = 0
for parent, sub in DEFAULT:
    full = f"{parent} – {sub}"
    try:
        cur.execute(
            "INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)", (full, "expense"))
        if cur.rowcount:
            inserted += 1
    except Exception as e:
        print("ERR", full, e)

conn.commit()
conn.close()
print("Inserted (or ignored existing):", inserted)
# scripts/insert_default_categories.py
# Inserts combined "Parent – Sub" categories into the database using the db package and SQLAlchemy
