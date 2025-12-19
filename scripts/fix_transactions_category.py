import sqlite3

DB = r"B:\Python\Project\LakshyaLedger\data\expense.db"

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Find transactions with subcategory but no category
cur.execute("""
SELECT t.id, s.category_id
FROM transactions t
JOIN subcategories s ON t.subcategory_id = s.id
WHERE t.category_id IS NULL
""")

rows = cur.fetchall()

for txn_id, cat_id in rows:
    cur.execute(
        "UPDATE transactions SET category_id = ? WHERE id = ?",
        (cat_id, txn_id)
    )

conn.commit()
conn.close()

print(f"Fixed {len(rows)} transactions with missing category_id.")
