import db.repository as repo
import sys
import os
from datetime import date

# ✅ Add project root to Python path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


print("Testing update_transaction...")

# CHANGE THIS if ID 1 doesn't exist
txn_id = 2

repo.update_transaction(
    txn_id=txn_id,
    txn_date=date.today(),
    amount=999.99,
    txn_type="expense",
    category_id=None,
    subcategory_id=None,
    note="EDIT TEST"
)

print("Update OK")
