# Split old categories into hierarchical Category + SubCategory

import os
import sys
import sqlite3

CURRENT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(CURRENT, ".."))
DB = os.path.join(ROOT, "data", "expense.db")

print("Using DB:", DB)

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Ensure new tables exist
cur.execute("""
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS subcategories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    FOREIGN KEY(category_id) REFERENCES categories(id)
)
""")

# Fetch old flat categories
cur.execute("SELECT id, name FROM categories")
rows = cur.fetchall()

print("Found", len(rows), "old categories")

for old_id, full_name in rows:
    if "–" in full_name:
        parent, child = [x.strip() for x in full_name.split("–", 1)]
    else:
        parent, child = "Miscellaneous", full_name

    # Insert or get parent
    cur.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (parent,))
    conn.commit()

    # get parent id
    cur.execute("SELECT id FROM categories WHERE name=?", (parent,))
    cat_id = cur.fetchone()[0]

    # Insert subcategory
    cur.execute("""
        INSERT OR IGNORE INTO subcategories(name, category_id)
        VALUES (?, ?)
    """, (child, cat_id))
    conn.commit()

print("Migration complete.")
conn.close()
print("DONE.")
