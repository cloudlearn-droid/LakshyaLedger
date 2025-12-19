# gui/budgets_window.py

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QComboBox, QLineEdit, QPushButton,
    QMessageBox
)

import db.repository as repo


class BudgetsWindow(QWidget):
    def __init__(self, ref_type=None, ref_id=None, on_saved=None):
        """
        ref_type: None | 'category' | 'subcategory'
        ref_id:   category_id or subcategory_id
        """
        super().__init__()

        self.ref_type = ref_type
        self.ref_id = ref_id
        self.on_saved = on_saved

        self.setWindowTitle("Set Budget")
        self.resize(340, 260)

        self._build_ui()
        self._load_categories()

        if self.ref_type and self.ref_id:
            self._load_existing_budget()

    # ---------------- UI ---------------- #

    def _build_ui(self):
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Category"))
        self.category_combo = QComboBox()
        self.category_combo.currentIndexChanged.connect(
            self._on_category_changed
        )
        layout.addWidget(self.category_combo)

        layout.addWidget(QLabel("Subcategory (optional)"))
        self.subcategory_combo = QComboBox()
        layout.addWidget(self.subcategory_combo)

        layout.addWidget(QLabel("Monthly Budget"))
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("e.g. 5000")
        layout.addWidget(self.amount_input)

        self.save_btn = QPushButton("Save Budget")
        self.save_btn.clicked.connect(self._save_budget)
        layout.addWidget(self.save_btn)

    # ---------------- Loaders ---------------- #

    def _load_categories(self):
        self.category_combo.clear()
        self.category_combo.addItem("(select)", None)

        for c in repo.get_parent_categories():
            self.category_combo.addItem(c.name, c.id)

        self._load_subcategories(None)

    def _load_subcategories(self, category_id):
        self.subcategory_combo.clear()
        self.subcategory_combo.addItem("(none)", None)

        if not category_id:
            return

        for s in repo.get_subcategories_by_parent(category_id):
            self.subcategory_combo.addItem(s.name, s.id)

    def _on_category_changed(self):
        self._load_subcategories(self.category_combo.currentData())

    # ---------------- Edit Mode ---------------- #

    def _load_existing_budget(self):
        """
        Prefill UI when editing from dashboard
        """
        if self.ref_type == "subcategory":
            sub = repo.get_subcategory(self.ref_id)
            if not sub:
                return

            # select category
            index = self.category_combo.findData(sub.category_id)
            self.category_combo.setCurrentIndex(index)

            # select subcategory
            sub_index = self.subcategory_combo.findData(sub.id)
            self.subcategory_combo.setCurrentIndex(sub_index)

            amount = repo.get_subcategory_budget(sub.id)
            if amount is not None:
                self.amount_input.setText(str(amount))

            # lock selectors
            self.category_combo.setEnabled(False)
            self.subcategory_combo.setEnabled(False)

        elif self.ref_type == "category":
            index = self.category_combo.findData(self.ref_id)
            self.category_combo.setCurrentIndex(index)

            amount = repo.get_category_budget(self.ref_id)
            if amount is not None:
                self.amount_input.setText(str(amount))

            self.category_combo.setEnabled(False)
            self.subcategory_combo.setEnabled(False)

    # ---------------- Save ---------------- #

    def _save_budget(self):
        cat_id = self.category_combo.currentData()
        sub_id = self.subcategory_combo.currentData()

        if not cat_id:
            QMessageBox.warning(self, "Missing", "Select a category")
            return

        try:
            amount = float(self.amount_input.text())
        except ValueError:
            QMessageBox.warning(self, "Invalid", "Enter a valid amount")
            return

        if sub_id:
            repo.set_budget(sub_id, amount)
        else:
            repo.set_category_budget(cat_id, amount)

        QMessageBox.information(self, "Saved", "Budget saved successfully")

        self.close()
        if self.on_saved:
            self.on_saved()
# gui/budgets_dashboard.py
