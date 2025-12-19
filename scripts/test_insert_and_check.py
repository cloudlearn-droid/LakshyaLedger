# scripts/test_insert_and_check.py
"""
One-file test script for LakshyaLedger.
- Inserts sample categories & transactions (multiple dates)
- Sets budgets for categories
- Prints budgets and monthly spent totals
- Prints a short transaction listing

Run from project root (so `import db.repository` works):
    python scripts/test_insert_and_check.py
"""

import db.repository as repo
from datetime import datetime, date, timedelta
import os
import sys

# ensure project root is on sys.path if run from a different cwd
ROOT = os.path.dirname(os.path.dirname(__file__)) if __file__.startswith(
    os.sep) else os.path.abspath(os.path.join(os.getcwd()))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def mk_date(iso: str):
    """Return date object from 'YYYY-MM-DD'"""
    return datetime.strptime(iso, "%Y-%m-%d").date()


def insert_sample_data():
    print("Inserting sample categories and transactions...")

    # categories we'll use
    categories = ["Food", "Transport", "Salary"]
    for c in categories:
        repo.get_or_create_category(c)

    # Set budgets (monthly) for Food and Transport
    repo.set_budget("Food", 1500.0)       # budget for Food
    repo.set_budget("Transport", 500.0)   # budget for Transport

    # Insert transactions across two months for testing monthly sums
    samples = [
        # current month entries
        (date.today().strftime("%Y-%m-05"), 200.0, "expense", "Food", "Lunch"),
        (date.today().strftime("%Y-%m-10"), 50.0, "expense", "Transport", "Taxi"),
        (date.today().strftime("%Y-%m-12"), 1200.0,
         "income", "Salary", "Salary for month"),
        (date.today().strftime("%Y-%m-14"), 400.0, "expense", "Food", "Dinner"),
        # previous month entries
        ((date.today().replace(day=1) - timedelta(days=1)).strftime("%Y-%m-05"),
         300.0, "expense", "Food", "Prev month groceries"),
        ((date.today().replace(day=1) - timedelta(days=1)).strftime("%Y-%m-12"),
         30.0, "expense", "Transport", "Prev month bus"),
    ]

    for d_str, amount, type_, category, note in samples:
        d = mk_date(d_str)
        txn = repo.add_transaction(
            date=d, amount=amount, type_=type_, category_name=category, note=note)
        print(
            f"  -> Inserted txn id={txn.id} | date={d} | amount={amount} | type={type_} | category={category}")


def print_budgets_and_spend():
    print("\nBudgets and monthly spent summary:")
    cats = repo.get_all_categories()
    # evaluate for current year-month
    curr_ym = datetime.now().strftime("%Y-%m")
    print(f"  Current month: {curr_ym}")
    for c in cats:
        budget = repo.get_budget(c.id)
        spent = repo.get_monthly_spent(c.id, year_month=curr_ym)
        print(f"  - {c.name} (id={c.id}): budget = {budget if budget is not None else 'Not Set'}, spent this month = {spent:.2f}")


def print_recent_transactions(limit=10):
    print(f"\nLast {limit} transactions (most recent first):")
    txns = repo.get_transactions(limit=limit)
    for t in txns:
        cat_name = t.category.name if getattr(
            t, "category", None) else "(none)"
        print(
            f"  id={t.id:3} | {t.date.isoformat()} | {t.type:7} | {t.amount:8.2f} | {cat_name:10} | {t.note or ''}")


def main():
    print("=== LakshyaLedger test script ===")
    insert_sample_data()
    print_budgets_and_spend()
    print_recent_transactions(20)
    print("\nTest script finished.")


if __name__ == "__main__":
    main()
# End of file: scripts/test_insert_and_check.py
