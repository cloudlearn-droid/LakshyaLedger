# scripts/day04_quick_check.py
# Robust Day04 quick check: inserts sample txns + prints budgets & monthly spent
# This script will try normal import and, if that fails, will load repository.py directly.

import os
import sys
from datetime import date

# try normal import first (preferred)
repo = None
try:
    # ensure project root on sys.path (best-effort)
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    import db.repository as repo
    print("Imported db.repository via package import.")
except Exception as e:
    print("Package import db.repository failed:", repr(e))
    # fallback: try to load repository.py directly
    repo_path = os.path.abspath(os.path.join(
        os.path.dirname(__file__), "..", "db", "repository.py"))
    print("Attempting to load repository directly from:", repo_path)
    if not os.path.exists(repo_path):
        raise SystemExit(
            f"repository.py not found at expected path: {repo_path}")
    import importlib.util
    spec = importlib.util.spec_from_file_location("repo_local", repo_path)
    repo_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(repo_mod)
    # provide a drop-in alias with expected function names
    repo = repo_mod
    print("Loaded repository.py as module 'repo_local' fallback.")

# --- start checks using 'repo' object ---
if repo is None:
    raise SystemExit("Could not import repository module (repo is None)")

print("\nRunning Day04 quick check...")

# 1) Ensure categories exist (idempotent)
parents = ["Food & Dining", "Transportation", "Miscellaneous"]
for p in parents:
    try:
        # repo may expose add_category or add_category; try common names
        if hasattr(repo, "add_category"):
            repo.add_category(p)
        elif hasattr(repo, "get_or_create_category"):
            repo.get_or_create_category(p)
        else:
            print(
                "Warning: repository has no add_category / get_or_create_category. Skipping creation.")
    except Exception as e:
        print("Warning while creating parent:", p, repr(e))

# 2) Ensure some subcategories exist
food_parent = None
# try several getter names
parent_list = []
if hasattr(repo, "get_parent_categories"):
    parent_list = repo.get_parent_categories(None)
elif hasattr(repo, "get_all_categories"):
    parent_list = repo.get_all_categories()
elif hasattr(repo, "get_categories"):
    parent_list = repo.get_categories()

for c in parent_list:
    try:
        name = getattr(c, "name", None)
        if name == "Food & Dining":
            food_parent = c
            break
    except Exception:
        continue

if food_parent:
    try:
        if hasattr(repo, "add_subcategory"):
            repo.add_subcategory(food_parent.id, "Groceries")
            repo.add_subcategory(food_parent.id, "Restaurants")
        elif hasattr(repo, "get_or_create_subcategory"):
            repo.get_or_create_subcategory("Food & Dining", "Groceries")
            repo.get_or_create_subcategory("Food & Dining", "Restaurants")
    except Exception as e:
        print("Warning while creating subs:", repr(e))
else:
    print("Warning: could not find 'Food & Dining' parent in repo; skipping subcategory creation.")

# 3) Add sample transactions (today)
print("Adding sample transactions...")
try:
    # Use names used by repository in this project: add_transaction(date, amount, type_, category, subcategory, ...)
    if hasattr(repo, "add_transaction"):
        repo.add_transaction(date=date.today(), amount=20.5, type_="expense",
                             category="Food & Dining", subcategory="Groceries", note="Day04 test 1")
        repo.add_transaction(date=date.today(), amount=35.0, type_="expense",
                             category="Food & Dining", subcategory="Restaurants", note="Day04 test 2")
        repo.add_transaction(date=date.today(), amount=100.0, type_="income",
                             category=None, subcategory=None, note="Day04 income test")
    else:
        raise RuntimeError("repository has no add_transaction()")
except Exception as e:
    print("Error adding sample transactions:", repr(e))

# 4) Set budget on Groceries subcategory (if available)
gro_id = None
if food_parent:
    try:
        if hasattr(repo, "get_subcategories_by_parent"):
            subs = repo.get_subcategories_by_parent(food_parent.id)
        elif hasattr(repo, "get_subcategories"):
            subs = repo.get_subcategories(food_parent.id)
        else:
            subs = []
        for s in subs:
            if getattr(s, "name", "").lower().startswith("grocer"):
                gro_id = getattr(s, "id", None)
                break
    except Exception as e:
        subs = []
        print("Warning while fetching subcategories:", repr(e))

if gro_id:
    try:
        if hasattr(repo, "set_budget"):
            repo.set_budget(gro_id, 50.0)
        elif hasattr(repo, "set_budget_for_sub"):
            repo.set_budget_for_sub(gro_id, 50.0)
        else:
            # fallback to generic setting API if present
            if hasattr(repo, "_set_setting"):
                repo._set_setting(f"budget_sub_{gro_id}", "50.0")
        print(f"Budget set: subcategory {gro_id} -> 50.0")
    except Exception as e:
        print("Warning setting budget:", repr(e))
else:
    print("Could not determine groceries subcategory id; skipping budget set.")

# 5) Print monthly spent for Groceries (if possible)
if gro_id:
    try:
        if hasattr(repo, "get_monthly_spent"):
            spent = repo.get_monthly_spent(gro_id)
            print(f"Monthly spent for subcategory {gro_id}: {spent:.2f}")
    except Exception as e:
        print("Warning getting monthly spent:", repr(e))

# 6) List last 10 transactions (try several getters)
print("\nLast 10 transactions:")
txns = []
if hasattr(repo, "get_transactions"):
    try:
        txns = repo.get_transactions(limit=10)
    except Exception as e:
        print("repo.get_transactions() failed:", repr(e))
elif hasattr(repo, "get_all_transactions"):
    try:
        txns = repo.get_all_transactions()
    except Exception as e:
        print("repo.get_all_transactions() failed:", repr(e))
else:
    print("No transactions getter found on repository.")

for t in txns:
    try:
        parent = "(none)"
        sub = "(none)"
        if getattr(t, "subcategory", None):
            sub = getattr(t.subcategory, "name", "(none)")
            if getattr(t.subcategory, "category", None):
                parent = getattr(t.subcategory.category, "name", parent)
        elif getattr(t, "category", None):
            parent = getattr(t.category, "name", parent)
        print(f"id={getattr(t, 'id', '?')} date={getattr(t, 'date', '')} amount={getattr(t, 'amount', '')} type={getattr(t, 'type', '')} parent={parent} sub={sub} note={getattr(t, 'note', '')}")
    except Exception as e:
        print("Error printing txn:", repr(e))

print("\nDay04 quick check completed.")
