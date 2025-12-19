from datetime import date
from typing import Optional, List, Tuple
from sqlalchemy import func, extract
from db import SessionLocal
from db.models import Category, SubCategory, Transaction, Setting
from collections import namedtuple
from sqlalchemy import extract
from datetime import date


# ============================
# SESSION
# ============================

def _get_session():
    return SessionLocal()


# ============================
# CATEGORIES
# ============================

def get_parent_categories() -> List[Category]:
    session = _get_session()
    try:
        return session.query(Category).order_by(Category.name).all()
    finally:
        session.close()


def get_subcategories_by_parent(category_id: int) -> List[SubCategory]:
    session = _get_session()
    try:
        return (
            session.query(SubCategory)
            .filter(SubCategory.category_id == category_id)
            .order_by(SubCategory.name)
            .all()
        )
    finally:
        session.close()


def get_subcategory(subcategory_id: int):
    session = _get_session()
    try:
        return session.query(SubCategory).filter(
            SubCategory.id == subcategory_id
        ).first()
    finally:
        session.close()


# ============================
# TRANSACTIONS
# ============================

def add_transaction(
    txn_date: date,
    amount: float,
    txn_type: str,
    category_id: Optional[int],
    subcategory_id: Optional[int],
    note: Optional[str],
):
    session = _get_session()
    try:
        txn = Transaction(
            date=txn_date,
            amount=float(amount),
            type=txn_type,
            category_id=category_id,
            subcategory_id=subcategory_id,
            note=note,
        )
        session.add(txn)
        session.commit()
    finally:
        session.close()


def get_transactions() -> List[Tuple]:
    """
    Returns fully resolved rows (NO lazy loading)
    """
    session = _get_session()
    try:
        rows = (
            session.query(
                Transaction.id,
                Transaction.date,
                Transaction.amount,
                Transaction.type,
                Category.name.label("category"),
                SubCategory.name.label("subcategory"),
            )
            .outerjoin(Category, Transaction.category_id == Category.id)
            .outerjoin(SubCategory, Transaction.subcategory_id == SubCategory.id)
            .order_by(Transaction.date.desc(), Transaction.id.desc())
            .all()
        )
        return rows
    finally:
        session.close()


def get_transaction_by_id(txn_id: int):
    session = _get_session()
    try:
        return session.query(Transaction).filter(Transaction.id == txn_id).first()
    finally:
        session.close()


def update_transaction(
    txn_id: int,
    txn_date: date,
    amount: float,
    txn_type: str,
    category_id: Optional[int],
    subcategory_id: Optional[int],
    note: Optional[str],
):
    session = _get_session()
    try:
        txn = session.query(Transaction).filter(
            Transaction.id == txn_id).first()
        if not txn:
            raise ValueError(f"Transaction {txn_id} not found")

        txn.date = txn_date
        txn.amount = float(amount)
        txn.type = txn_type
        txn.category_id = category_id
        txn.subcategory_id = subcategory_id
        txn.note = note

        session.commit()
    finally:
        session.close()


# ============================
# SETTINGS / BUDGETS
# ============================

def _get_setting(key: str) -> Optional[str]:
    session = _get_session()
    try:
        s = session.query(Setting).filter(Setting.key == key).first()
        return s.value if s else None
    finally:
        session.close()


def _set_setting(key: str, value: str):
    session = _get_session()
    try:
        s = session.query(Setting).filter(Setting.key == key).first()
        if s:
            s.value = value
        else:
            session.add(Setting(key=key, value=value))
        session.commit()
    finally:
        session.close()


def _delete_setting(key: str):
    session = _get_session()
    try:
        session.query(Setting).filter(
            Setting.key == key
        ).delete()
        session.commit()
    finally:
        session.close()


def set_category_budget(category_id: int, amount: float):
    _set_setting(f"budget_cat_{category_id}", str(float(amount)))


def set_subcategory_budget(subcategory_id: int, amount: float):
    _set_setting(f"budget_sub_{subcategory_id}", str(float(amount)))


def get_category_budget(category_id: int) -> Optional[float]:
    val = _get_setting(f"budget_cat_{category_id}")
    return float(val) if val else None


def get_subcategory_budget(subcategory_id: int) -> Optional[float]:
    val = _get_setting(f"budget_sub_{subcategory_id}")
    return float(val) if val else None


def get_subcategory(subcategory_id: int):
    session = _get_session()
    try:
        return session.query(SubCategory).filter(
            SubCategory.id == subcategory_id
        ).first()
    finally:
        session.close()


# ============================
# ANALYTICS — MONTHLY
# ============================

def get_monthly_income(year: int, month: int) -> float:
    session = _get_session()
    try:
        val = (
            session.query(func.coalesce(func.sum(Transaction.amount), 0.0))
            .filter(
                Transaction.type == "income",
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
            .scalar()
        )
        return float(val or 0.0)
    finally:
        session.close()


def get_monthly_expense(year: int, month: int) -> float:
    session = _get_session()
    try:
        val = (
            session.query(func.coalesce(func.sum(Transaction.amount), 0.0))
            .filter(
                Transaction.type == "expense",
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
            .scalar()
        )
        return float(val or 0.0)
    finally:
        session.close()


def get_biggest_expense_category(year: int, month: int) -> Optional[Tuple[str, float]]:
    session = _get_session()
    try:
        row = (
            session.query(
                Category.name,
                func.sum(Transaction.amount).label("total"),
            )
            .join(Transaction, Transaction.category_id == Category.id)
            .filter(
                Transaction.type == "expense",
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
            .group_by(Category.name)
            .order_by(func.sum(Transaction.amount).desc())
            .first()
        )
        return (row[0], float(row[1])) if row else None
    finally:
        session.close()


def get_biggest_expense_subcategory(year: int, month: int) -> Optional[Tuple[str, float]]:
    session = _get_session()
    try:
        row = (
            session.query(
                SubCategory.name,
                func.sum(Transaction.amount).label("total"),
            )
            .join(Transaction, Transaction.subcategory_id == SubCategory.id)
            .filter(
                Transaction.type == "expense",
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
            .group_by(SubCategory.name)
            .order_by(func.sum(Transaction.amount).desc())
            .first()
        )
        return (row[0], float(row[1])) if row else None
    finally:
        session.close()


# ============================
# CHART DATA
# ============================

def get_expense_by_category_month(year: int, month: int) -> List[Tuple[str, float]]:
    session = _get_session()
    try:
        rows = (
            session.query(
                Category.name,
                func.sum(Transaction.amount),
            )
            .join(Transaction, Transaction.category_id == Category.id)
            .filter(
                Transaction.type == "expense",
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
            .group_by(Category.name)
            .all()
        )
        return [(r[0], float(r[1])) for r in rows]
    finally:
        session.close()


def get_expense_by_category_year(year: int) -> List[Tuple[str, float]]:
    session = _get_session()
    try:
        rows = (
            session.query(
                Category.name,
                func.sum(Transaction.amount),
            )
            .join(Transaction, Transaction.category_id == Category.id)
            .filter(
                Transaction.type == "expense",
                extract("year", Transaction.date) == year,
            )
            .group_by(Category.name)
            .all()
        )
        return [(r[0], float(r[1])) for r in rows]
    finally:
        session.close()

# ============================
# BUDGET CHECK
# ============================


def is_any_budget_exceeded(year: int, month: int) -> bool:
    session = _get_session()
    try:
        # Subcategory budgets
        subs = session.query(SubCategory.id).all()
        for (sid,) in subs:
            budget = get_subcategory_budget(sid)
            if budget is None:
                continue

            spent = (
                session.query(func.coalesce(func.sum(Transaction.amount), 0.0))
                .filter(
                    Transaction.subcategory_id == sid,
                    Transaction.type == "expense",
                    extract("year", Transaction.date) == year,
                    extract("month", Transaction.date) == month,
                )
                .scalar()
            )
            if spent and spent > budget:
                return True

        # Category budgets
        cats = session.query(Category.id).all()
        for (cid,) in cats:
            budget = get_category_budget(cid)
            if budget is None:
                continue

            spent = (
                session.query(func.coalesce(func.sum(Transaction.amount), 0.0))
                .filter(
                    Transaction.category_id == cid,
                    Transaction.type == "expense",
                    extract("year", Transaction.date) == year,
                    extract("month", Transaction.date) == month,
                )
                .scalar()
            )
            if spent and spent > budget:
                return True

        return False
    finally:
        session.close()


def get_monthly_balance(year: int, month: int) -> float:
    income = get_monthly_income(year, month)
    expense = get_monthly_expense(year, month)
    return income - expense

# ============================
# COMPATIBILITY ANALYTICS APIS
# ============================


def get_monthly_expense_by_category(year: int, month: int):
    """
    Returns list of tuples:
    [(category_name, total_amount), ...]
    Used by ChartsPanel (monthly pie)
    """
    return get_expense_by_category_month(year, month)


def get_yearly_expense_by_category(year: int):
    """
    Returns list of tuples:
    [(category_name, total_amount), ...]
    Used by ChartsPanel (yearly pie)
    """
    return get_expense_by_category_year(year)

# ---------------- Budgets ---------------- #


def set_budget(subcategory_id: int, amount: float):
    """
    Save monthly budget for a subcategory
    """
    session = _get_session()
    try:
        key = f"budget_sub_{subcategory_id}"
        _set_setting(key, str(float(amount)))
        session.commit()
    finally:
        session.close()


def set_category_budget(category_id: int, amount: float):
    """
    Save monthly budget for a category
    """
    session = _get_session()
    try:
        key = f"budget_cat_{category_id}"
        _set_setting(key, str(float(amount)))
        session.commit()
    finally:
        session.close()

# ---------------- Budget Dashboard ---------------- #


def get_budget_summary(year: int, month: int):
    """
    Returns list of dicts:
    [
        {
            category,
            category_id,
            subcategory,
            subcategory_id,
            budget,
            spent,
            status
        }
    ]
    """
    session = _get_session()
    results = []

    try:
        # ---------- Subcategory budgets ----------
        subs = session.query(SubCategory).all()
        for s in subs:
            key = f"budget_sub_{s.id}"
            budget_val = _get_setting(key)
            if not budget_val:
                continue

            spent = (
                session.query(func.coalesce(func.sum(Transaction.amount), 0.0))
                .filter(
                    Transaction.subcategory_id == s.id,
                    Transaction.type == "expense",
                    extract("year", Transaction.date) == year,
                    extract("month", Transaction.date) == month,
                )
                .scalar()
            )

            budget = float(budget_val)
            status = "OVER" if spent > budget else "OK"

            results.append({
                "category": s.category.name,
                "category_id": s.category.id,
                "subcategory": s.name,
                "subcategory_id": s.id,
                "budget": budget,
                "spent": spent,
                "status": status,
            })

        # ---------- Category-only budgets ----------
        cats = session.query(Category).all()
        for c in cats:
            key = f"budget_cat_{c.id}"
            budget_val = _get_setting(key)
            if not budget_val:
                continue

            spent = (
                session.query(func.coalesce(func.sum(Transaction.amount), 0.0))
                .filter(
                    Transaction.category_id == c.id,
                    Transaction.subcategory_id == None,
                    Transaction.type == "expense",
                    extract("year", Transaction.date) == year,
                    extract("month", Transaction.date) == month,
                )
                .scalar()
            )

            budget = float(budget_val)
            status = "OVER" if spent > budget else "OK"

            results.append({
                "category": c.name,
                "category_id": c.id,
                "subcategory": "(All)",
                "subcategory_id": None,
                "budget": budget,
                "spent": spent,
                "status": status,
            })

        return results

    finally:
        session.close()


def delete_subcategory_budget(subcategory_id: int):
    key = f"budget_sub_{subcategory_id}"
    _delete_setting(key)


def delete_category_budget(category_id: int):
    key = f"budget_cat_{category_id}"
    _delete_setting(key)


def delete_transaction(txn_id: int):
    session = _get_session()
    try:
        session.query(Transaction).filter(
            Transaction.id == txn_id
        ).delete()
        session.commit()
    finally:
        session.close()

# ============================
# EXPORT HELPERS (READ ONLY)
# ============================


ExportRow = namedtuple(
    "ExportRow",
    ["date", "amount", "type", "category", "subcategory", "note"]
)


def get_transactions_for_month(year: int, month: int):
    """
    Returns flattened rows safe for export
    """
    session = _get_session()
    rows = []

    try:
        q = (
            session.query(
                Transaction.date,
                Transaction.amount,
                Transaction.type,
                Category.name,
                SubCategory.name,
                Transaction.note
            )
            .outerjoin(Category, Transaction.category_id == Category.id)
            .outerjoin(SubCategory, Transaction.subcategory_id == SubCategory.id)
            .filter(
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month
            )
            .order_by(Transaction.date.desc())
        )

        for d, amt, ttype, cat, sub, note in q.all():
            rows.append(
                ExportRow(
                    date=d,
                    amount=amt,
                    type=ttype,
                    category=cat,
                    subcategory=sub,
                    note=note
                )
            )

        return rows

    finally:
        session.close()

# End of db/repository.py
