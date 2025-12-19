# scripts/add_subcategory_column.py
import sqlite3
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(ROOT, "data", "expense.db")
print("DB:", DB)
conn = sqlite3.connect(DB)
cur = conn.cursor()

# check existing columns
cur.execute("PRAGMA table_info(transactions)")
cols = [c[1] for c in cur.fetchall()]
print("Existing transaction columns:", cols)
if "subcategory_id" in cols:
    print("Column subcategory_id already exists -- nothing to do.")
else:
    print("Adding subcategory_id column (NULLable INTEGER).")
    cur.execute("ALTER TABLE transactions ADD COLUMN subcategory_id INTEGER")
    conn.commit()
    print("Added column.")
conn.close()
