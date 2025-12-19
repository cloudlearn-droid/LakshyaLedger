from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import QDate

from db.repository import (
    get_monthly_income,
    get_monthly_expense,
    get_monthly_balance,
    get_biggest_expense_category,
    get_biggest_expense_subcategory,
)


class DashboardPanel(QWidget):
    def __init__(self):
        super().__init__()

        self._build_ui()
        self.refresh()

    # -------------------------------------------------
    # UI
    # -------------------------------------------------
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        self.lbl_income = QLabel()
        self.lbl_expense = QLabel()
        self.lbl_balance = QLabel()
        self.lbl_top_cat = QLabel()
        self.lbl_top_sub = QLabel()

        for lbl in (
            self.lbl_income,
            self.lbl_expense,
            self.lbl_balance,
            self.lbl_top_cat,
            self.lbl_top_sub,
        ):
            lbl.setStyleSheet("font-size:14px;")

        layout.addWidget(self.lbl_income)
        layout.addWidget(self.lbl_expense)
        layout.addWidget(self.lbl_balance)
        layout.addWidget(self.lbl_top_cat)
        layout.addWidget(self.lbl_top_sub)

        layout.addStretch()

    # -------------------------------------------------
    # CALLED BY MainWindow (LOCKED API)
    # -------------------------------------------------
    def update_values(self, income, expense, net, top_category):
        self.lbl_income.setText(f"Monthly Income: ₹ {income:,.2f}")
        self.lbl_expense.setText(f"Monthly Expense: ₹ {expense:,.2f}")
        self.lbl_balance.setText(f"Net Balance: ₹ {net:,.2f}")

        if top_category:
            self.lbl_top_cat.setText(
                f"Top Category: {top_category[0]} (₹ {top_category[1]:,.2f})"
            )
        else:
            self.lbl_top_cat.setText("Top Category: —")

        # Subcategory is optional here
        self.lbl_top_sub.setText("")

    # -------------------------------------------------
    # INTERNAL REFRESH (USED ON STARTUP)
    # -------------------------------------------------
    def refresh(self):
        today = QDate.currentDate()
        year = today.year()
        month = today.month()

        income = get_monthly_income(year, month)
        expense = get_monthly_expense(year, month)
        balance = get_monthly_balance(year, month)

        top_cat = get_biggest_expense_category(year, month)
        top_sub = get_biggest_expense_subcategory(year, month)

        self.lbl_income.setText(f"Monthly Income: ₹ {income:,.2f}")
        self.lbl_expense.setText(f"Monthly Expense: ₹ {expense:,.2f}")
        self.lbl_balance.setText(f"Net Balance: ₹ {balance:,.2f}")

        if top_cat:
            self.lbl_top_cat.setText(
                f"Top Category: {top_cat[0]} (₹ {top_cat[1]:,.2f})"
            )
        else:
            self.lbl_top_cat.setText("Top Category: —")

        if top_sub:
            self.lbl_top_sub.setText(
                f"Top Subcategory: {top_sub[0]} (₹ {top_sub[1]:,.2f})"
            )
        else:
            self.lbl_top_sub.setText("Top Subcategory: —")
