from db.repository import (
    get_monthly_income,
    get_monthly_expense,
    get_monthly_balance,
    get_biggest_expense_category,
    get_biggest_expense_subcategory,
    get_expense_by_category_month,
    get_expense_by_category_year,
)
import sys
import os

print("Starting Day 05 analytics test...")

# ---- ensure project root is on sys.path ----
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

print("sys.path[0] =", sys.path[0])

# ---- import analytics directly (NO alias) ----

print("Repository functions imported successfully.")

print("\n=== DAY 05 ANALYTICS TEST ===")

print("Monthly Income:", get_monthly_income())
print("Monthly Expense:", get_monthly_expense())
print("Monthly Balance:", get_monthly_balance())

cat, amt = get_biggest_expense_category()
print("Biggest Category:", cat, amt)

sub, amt = get_biggest_expense_subcategory()
print("Biggest Subcategory:", sub, amt)

print("\nExpense by Category (Month):")
rows = get_expense_by_category_month()
if not rows:
    print("  (no data)")
for c, v in rows:
    print(" ", c, "=>", v)

print("\nExpense by Category (Year):")
year_data = get_expense_by_category_year()
if not year_data:
    print("  (no data)")
for c, v in year_data.items():
    print(" ", c, "=>", v)

print("\nDay 05 analytics test completed successfully.")
