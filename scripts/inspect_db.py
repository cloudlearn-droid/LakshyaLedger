# scripts/inspect_db.py
import sqlite3
from pathlib import Path

db_path = Path("data/expense.db")
if not db_path.exists():
    raise SystemExit(f"{db_path} not found. Run from project root.")

conn = sqlite3.connect(db_path)
cur = conn.cursor()

print("Tables:")
for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table';"):
    print(" -", row[0])

print("\nTransactions count:")
cnt = cur.execute("SELECT COUNT(*) FROM transactions;").fetchone()[0]
print(cnt)

print("\nLatest 10 transactions:")
rows = cur.execute(
    "SELECT id, date, amount, type, note FROM transactions ORDER BY date DESC LIMIT 10;").fetchall()
for r in rows:
    print(r)

conn.close()
