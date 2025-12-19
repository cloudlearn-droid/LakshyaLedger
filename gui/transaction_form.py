# gui/transaction_form.py

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QTextEdit, QDateEdit,
    QMessageBox
)
from PySide6.QtCore import QDate
import db.repository as repo


class TransactionForm(QWidget):
    def __init__(self, txn_id=None, on_saved=None, auto_close=False):
        super().__init__()
        self.txn_id = txn_id
        self.on_saved = on_saved
        self.auto_close = auto_close

        self._build_ui()
        self._load_categories()

        if self.txn_id:
            self._load_existing_transaction()

    # ---------------- UI ----------------

    def _build_ui(self):
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Date"))
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        layout.addWidget(self.date_edit)

        layout.addWidget(QLabel("Amount"))
        self.amount_edit = QLineEdit()
        layout.addWidget(self.amount_edit)

        layout.addWidget(QLabel("Type"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["expense", "income"])
        layout.addWidget(self.type_combo)

        layout.addWidget(QLabel("Category"))
        self.category_combo = QComboBox()
        layout.addWidget(self.category_combo)

        layout.addWidget(QLabel("Subcategory"))
        self.subcategory_combo = QComboBox()
        layout.addWidget(self.subcategory_combo)

        layout.addWidget(QLabel("Note"))
        self.note_edit = QTextEdit()
        layout.addWidget(self.note_edit)

        self.save_btn = QPushButton(
            "Update Transaction" if self.txn_id else "Save Transaction"
        )
        self.save_btn.clicked.connect(self._save)
        layout.addWidget(self.save_btn)

        self.category_combo.currentIndexChanged.connect(
            self._load_subcategories
        )

    # ---------------- Loaders ----------------

    def _load_categories(self):
        self.category_combo.clear()
        self.category_combo.addItem("(none)", None)

        for c in repo.get_parent_categories():
            self.category_combo.addItem(c.name, c.id)

        self._load_subcategories()

    def _load_subcategories(self):
        self.subcategory_combo.clear()
        self.subcategory_combo.addItem("(none)", None)

        cat_id = self.category_combo.currentData()
        if not cat_id:
            return

        for s in repo.get_subcategories_by_parent(cat_id):
            self.subcategory_combo.addItem(s.name, s.id)

    def _load_existing_transaction(self):
        t = repo.get_transaction_by_id(self.txn_id)
        if not t:
            QMessageBox.critical(self, "Error", "Transaction not found")
            self.close()
            return

        # ✅ correct QDate conversion
        self.date_edit.setDate(QDate(t.date.year, t.date.month, t.date.day))
        self.amount_edit.setText(str(t.amount))
        self.type_combo.setCurrentText(t.type)
        self.note_edit.setPlainText(t.note or "")

        # category + subcategory
        if t.category_id:
            idx = self.category_combo.findData(t.category_id)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)

        if t.subcategory_id:
            self._load_subcategories()
            idx = self.subcategory_combo.findData(t.subcategory_id)
            if idx >= 0:
                self.subcategory_combo.setCurrentIndex(idx)

    # ---------------- Save ----------------

    def _save(self):
        try:
            if self.txn_id:
                repo.update_transaction(
                    txn_id=self.txn_id,
                    txn_date=self.date_edit.date().toPython(),
                    amount=float(self.amount_edit.text()),
                    txn_type=self.type_combo.currentText(),
                    category_id=self.category_combo.currentData(),
                    subcategory_id=self.subcategory_combo.currentData(),
                    note=self.note_edit.toPlainText() or None,
                )
            else:
                repo.add_transaction(
                    txn_date=self.date_edit.date().toPython(),
                    amount=float(self.amount_edit.text()),
                    txn_type=self.type_combo.currentText(),
                    category_id=self.category_combo.currentData(),
                    subcategory_id=self.subcategory_combo.currentData(),
                    note=self.note_edit.toPlainText() or None,
                )

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        if self.on_saved:
            self.on_saved()

        if self.auto_close:
            self.close()
        else:
            # reset form for next entry
            self.amount_edit.clear()
            self.note_edit.clear()
            self.date_edit.setDate(QDate.currentDate())
