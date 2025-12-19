# gui/main_window.py

from datetime import date
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QSplitter, QMenu, QMessageBox,
    QTableWidget, QTableWidgetItem, QFileDialog
)
from PySide6.QtCore import Qt, QDate

import csv
from openpyxl import Workbook

import db.repository as repo
from gui.transaction_form import TransactionForm
from gui.dashboard_panel import DashboardPanel
from gui.charts_panel import ChartsPanel
from gui.budgets_window import BudgetsWindow
from gui.budgets_dashboard import BudgetsDashboard


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LakshyaLedger")
        self.resize(1400, 900)

        self._edit_txn_window = None
        self._build_ui()
        self.reload_all()

    # ---------------- UI ----------------

    def _build_ui(self):
        root = QHBoxLayout(self)
        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        # LEFT — Transaction Form
        left = QWidget()
        left_layout = QVBoxLayout(left)

        self.txn_form = TransactionForm(
            on_saved=self._on_txn_saved,
            auto_close=False
        )
        left_layout.addWidget(self.txn_form)

        self.set_budget_btn = QPushButton("Set Budget")
        self.set_budget_btn.setFixedHeight(40)
        self.set_budget_btn.clicked.connect(self.open_budgets)
        left_layout.addWidget(self.set_budget_btn)

        left_layout.addStretch()
        splitter.addWidget(left)

        # CENTER — Transactions Table + Export + Budgets
        center = QWidget()
        center_layout = QVBoxLayout(center)

        self.txn_table = QTableWidget(0, 5)
        self.txn_table.setHorizontalHeaderLabels(
            ["Date", "Amount", "Type", "Category", "Subcategory"]
        )
        self.txn_table.horizontalHeader().setStretchLastSection(True)
        self.txn_table.setEditTriggers(QTableWidget.NoEditTriggers)

        self.txn_table.cellDoubleClicked.connect(self._edit_transaction)
        self.txn_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.txn_table.customContextMenuRequested.connect(
            self._transaction_context_menu
        )

        center_layout.addWidget(self.txn_table)

        # Export buttons
        export_bar = QWidget()
        export_layout = QHBoxLayout(export_bar)
        export_layout.setContentsMargins(0, 6, 0, 6)

        self.export_csv_btn = QPushButton("Export CSV (This Month)")
        self.export_excel_btn = QPushButton("Export Excel (This Month)")

        self.export_csv_btn.clicked.connect(self.export_csv)
        self.export_excel_btn.clicked.connect(self.export_excel)

        export_layout.addStretch()
        export_layout.addWidget(self.export_csv_btn)
        export_layout.addWidget(self.export_excel_btn)

        center_layout.addWidget(export_bar)

        self.budgets_dashboard = BudgetsDashboard()
        center_layout.addWidget(self.budgets_dashboard)

        splitter.addWidget(center)

        # RIGHT — Dashboard + Charts
        right = QWidget()
        right_layout = QVBoxLayout(right)

        self.dashboard_panel = DashboardPanel()
        right_layout.addWidget(self.dashboard_panel)

        self.charts_panel = ChartsPanel()
        right_layout.addWidget(self.charts_panel)

        right_layout.addStretch()
        splitter.addWidget(right)

        splitter.setSizes([280, 860, 260])

    # ---------------- Transactions ----------------

    def reload_transactions(self):
        rows = repo.get_transactions()
        self.txn_table.setRowCount(0)

        for t in rows:
            r = self.txn_table.rowCount()
            self.txn_table.insertRow(r)

            self.txn_table.setItem(r, 0, QTableWidgetItem(str(t.date)))
            self.txn_table.setItem(r, 1, QTableWidgetItem(f"{t.amount:.2f}"))
            self.txn_table.setItem(r, 2, QTableWidgetItem(t.type))
            self.txn_table.setItem(r, 3, QTableWidgetItem(t.category or ""))
            self.txn_table.setItem(r, 4, QTableWidgetItem(t.subcategory or ""))

            self.txn_table.item(r, 0).setData(Qt.UserRole, t.id)

    def _edit_transaction(self, row, col):
        txn_id = self.txn_table.item(row, 0).data(Qt.UserRole)
        if not txn_id:
            return

        self._edit_txn_window = TransactionForm(
            txn_id=txn_id,
            on_saved=self._on_txn_saved,
            auto_close=True
        )
        self._edit_txn_window.show()
        self._edit_txn_window.raise_()
        self._edit_txn_window.activateWindow()

    def _transaction_context_menu(self, pos):
        row = self.txn_table.rowAt(pos.y())
        if row < 0:
            return

        menu = QMenu(self)
        delete_action = menu.addAction("Delete Transaction")
        action = menu.exec(self.txn_table.viewport().mapToGlobal(pos))

        if action == delete_action:
            self._delete_transaction(row)

    def _delete_transaction(self, row):
        txn_id = self.txn_table.item(row, 0).data(Qt.UserRole)
        if QMessageBox.question(
            self, "Confirm Delete", "Delete this transaction?"
        ) != QMessageBox.Yes:
            return

        repo.delete_transaction(txn_id)
        self._on_txn_saved()

    # ---------------- Export ----------------

    def export_csv(self):
        from PySide6.QtWidgets import QFileDialog
        from datetime import date
        import csv

        today = date.today()
        year, month = today.year, today.month

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save CSV",
            f"lakshyaledger_{year}_{month:02d}.csv",
            "CSV Files (*.csv)"
        )
        if not path:
            return
        rows = repo.get_transactions_for_month(year, month)

        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Date", "Amount", "Type", "Category", "Subcategory", "Note"
            ])

            for t in rows:
                writer.writerow([
                    t.date,
                    t.amount,
                    t.type,
                    t.category or "",
                    t.subcategory or "",
                    t.note or ""
                ])

    def export_excel(self):
        from PySide6.QtWidgets import QFileDialog
        from datetime import date
        from openpyxl import Workbook

        today = date.today()
        year, month = today.year, today.month

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Excel",
            f"lakshyaledger_{year}_{month:02d}.xlsx",
            "Excel Files (*.xlsx)"
        )
        if not path:
            return
        rows = repo.get_transactions_for_month(year, month)

        wb = Workbook()
        ws = wb.active
        ws.title = "Transactions"
        ws.append([
            "Date", "Amount", "Type", "Category", "Subcategory", "Note"
        ])

        for t in rows:
            ws.append([
                str(t.date),
                t.amount,
                t.type,
                t.category or "",
                t.subcategory or "",
                t.note or ""
            ])
        wb.save(path)

    # ---------------- Budgets ----------------

    def open_budgets(self):
        self._budget_win = BudgetsWindow(on_saved=self._on_budget_changed)
        self._budget_win.show()

    def _on_budget_changed(self):
        self.budgets_dashboard.reload()
        self._update_budget_warning()

    # ---------------- Callbacks ----------------

    def _on_txn_saved(self):
        self.reload_transactions()
        self.budgets_dashboard.reload()
        self.dashboard_panel.refresh()
        self.charts_panel.reload_charts()
        self._update_budget_warning()

    # ---------------- Reload ----------------

    def reload_all(self):
        self.reload_transactions()
        self.reload_dashboard()
        self.charts_panel.reload_charts()
        self.budgets_dashboard.reload()
        self._update_budget_warning()

    def reload_dashboard(self):
        today = QDate.currentDate()
        y, m = today.year(), today.month()

        income = repo.get_monthly_income(y, m)
        expense = repo.get_monthly_expense(y, m)
        net = income - expense
        top_cat = repo.get_biggest_expense_category(y, m)

        self.dashboard_panel.update_values(
            income=income,
            expense=expense,
            net=net,
            top_category=top_cat
        )

    def _update_budget_warning(self):
        from datetime import date
        today = date.today()

        exceeded = repo.is_any_budget_exceeded(today.year, today.month)

        if exceeded:
            self.setWindowTitle("LakshyaLedger ⚠ OVER BUDGET!")
        else:
            self.setWindowTitle("LakshyaLedger")
