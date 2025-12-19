# scripts/cleanup_combined_categories.py
import sqlite3
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(ROOT, "data", "expense.db")
print("DB:", DB)
conn = sqlite3.connect(DB)
cur = conn.cursor()

cur.execute("SELECT id, name FROM categories")
rows = cur.fetchall()
print("Total category rows to examine:", len(rows))

migrated = 0
for cid, name in rows:
    if "–" in name:
        parent, child = [x.strip() for x in name.split("–", 1)]
    elif "-" in name:
        # fallback if hyphen used instead
        parent, child = [x.strip() for x in name.split("-", 1)]
    else:
        continue

    # create parent if not exists
    cur.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (parent,))
    conn.commit()
    cur.execute("SELECT id FROM categories WHERE name=?", (parent,))
    parent_id = cur.fetchone()[0]

    # create subcategory under parent
    cur.execute(
        "INSERT OR IGNORE INTO subcategories(name, category_id) VALUES(?, ?)", (child, parent_id))
    conn.commit()

    # Remove the old combined row (the one with id=cid)
    try:
        cur.execute("DELETE FROM categories WHERE id=?", (cid,))
        conn.commit()
        migrated += 1
        print(
            f" Migrated and removed combined: '{name}' -> parent='{parent}', sub='{child}'")
    except Exception as e:
        print(" Failed to delete combined row id", cid, e)

print("Migration/cleanup done — removed", migrated, "combined rows.")
conn.close()
