from datetime import date
import db.repository as repo

rows = repo.get_transactions_for_date(date.today())
print("Rows:", len(rows))

for r in rows[:3]:
    print(r.date, r.amount, r.category, r.subcategory)
