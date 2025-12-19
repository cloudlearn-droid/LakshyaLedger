import sys
import os

# --- ensure project root is on sys.path ---
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

print("sys.path[0] =", sys.path[0])

import db.repository as repo

print("=== Parent categories ===")
parents = repo.get_parent_categories("expense")
print("Count:", len(parents))
for p in parents[:5]:
    print(p.id, p.name)

print("\n=== Subcategories for first parent ===")
if parents:
    subs = repo.get_subcategories_by_category(parents[0].id)
    print("Count:", len(subs))
    for s in subs[:5]:
        print(s.id, s.name)
else:
    print("No parents found")

print("\n=== Attempting to add test transaction ===")
try:
    repo.add_transaction(
        date="2025-12-16",
        amount=123.45,
        txn_type="expense",
        category_id=parents[0].id if parents else None,
        subcategory_id=subs[0].id if parents and subs else None,
        note="repo sanity test"
    )
    print("Transaction insert: OK")
except Exception as e:
    print("Transaction insert FAILED:", repr(e))

print("\n=== Transactions ===")
txns = repo.get_all_transactions()
print("Count:", len(txns))
for t in txns[:3]:
    print(
        t.id,
        t.amount,
        "cat=",
        t.category.name if t.category else None,
        "sub=",
        t.subcategory.name if t.subcategory else None,
    )
