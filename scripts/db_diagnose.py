# scripts/db_diagnose.py
import sqlite3
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(ROOT, "data", "expense.db")
print("DB:", DB)
conn = sqlite3.connect(DB)
cur = conn.cursor()


def show_table_info(tbl):
    print("\n---", tbl, "---")
    try:
        cur.execute(f"PRAGMA table_info({tbl})")
        cols = cur.fetchall()
        if not cols:
            print("No such table")
            return
        for c in cols:
            print(c)
        cur.execute(f"SELECT COUNT(*) FROM {tbl}")
        print("Rows:", cur.fetchone()[0])
        cur.execute(f"SELECT * FROM {tbl} LIMIT 5")
        rows = cur.fetchall()
        for r in rows:
            print(r)
    except Exception as e:
        print("ERR:", e)


show_table_info("categories")
show_table_info("subcategories")
show_table_info("transactions")
show_table_info("settings")

conn.close()
