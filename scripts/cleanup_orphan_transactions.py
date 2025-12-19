import sqlite3

DB = r"B:\Python\Project\LakshyaLedger\data\expense.db"

conn = sqlite3.connect(DB)
cur = conn.cursor()

cur.execute("""
DELETE FROM transactions
WHERE category_id IS NULL AND subcategory_id IS NULL
""")

deleted = cur.rowcount

conn.commit()
conn.close()

print(f"Removed {deleted} orphan transactions.")
