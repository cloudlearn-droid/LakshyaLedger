# gui/budgets_dashboard.py

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QMenu, QMessageBox
)
from PySide6.QtCore import Qt
from datetime import date
import db.repository as repo
from gui.budgets_window import BudgetsWindow


class BudgetsDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self._edit_window = None  # 🔒 HOLD REFERENCE
        self._build_ui()
        self.reload()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("Budgets Summary (This Month)")
        title.setStyleSheet("font-weight: bold;")
        layout.addWidget(title)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Category", "Subcategory", "Budget", "Spent", "Status"]
        )
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setStretchLastSection(True)

        self.table.cellDoubleClicked.connect(self._edit_budget)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._context_menu)

        layout.addWidget(self.table)

    # ---------------- reload ----------------

    def reload(self):
        today = date.today()
        rows = repo.get_budget_summary(today.year, today.month)

        self.table.setRowCount(0)

        for r in rows:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(r["category"]))
            self.table.setItem(row, 1, QTableWidgetItem(r["subcategory"]))
            self.table.setItem(row, 2, QTableWidgetItem(f"{r['budget']:.2f}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{r['spent']:.2f}"))

            status_item = QTableWidgetItem(r["status"])
            status_item.setForeground(
                Qt.red if r["status"] == "OVER" else Qt.green)
            self.table.setItem(row, 4, status_item)

            # 🔒 STORE IDENTIFIER
            if r["subcategory"] != "(All)":
                status_item.setData(
                    Qt.UserRole, ("subcategory", r["subcategory_id"]))
            else:
                status_item.setData(
                    Qt.UserRole, ("category", r["category_id"]))

    # ---------------- edit ----------------

    def _edit_budget(self, row, col):
        item = self.table.item(row, 4)
        if not item:
            return

        ref_type, ref_id = item.data(Qt.UserRole)

        self._edit_window = BudgetsWindow(
            ref_type=ref_type,
            ref_id=ref_id,
            on_saved=self.reload
        )
        self._edit_window.show()
        self._edit_window.raise_()
        self._edit_window.activateWindow()

    # ---------------- delete ----------------

    def _context_menu(self, pos):
        row = self.table.rowAt(pos.y())
        if row < 0:
            return

        menu = QMenu(self)
        delete_action = menu.addAction("Delete Budget")
        action = menu.exec(self.table.viewport().mapToGlobal(pos))

        if action == delete_action:
            self._delete_budget(row)

    def _delete_budget(self, row):
        item = self.table.item(row, 4)
        ref_type, ref_id = item.data(Qt.UserRole)

        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            "Delete this budget?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm != QMessageBox.Yes:
            return

        if ref_type == "subcategory":
            repo.delete_subcategory_budget(ref_id)
        else:
            repo.delete_category_budget(ref_id)

        self.reload()
        # notify main window to re-check budget warning
        parent = self.parent()
        while parent:
            if hasattr(parent, "_update_budget_warning"):
                parent._update_budget_warning()
                break
            parent = parent.parent()

# End of gui/budgets_dashboard.py
