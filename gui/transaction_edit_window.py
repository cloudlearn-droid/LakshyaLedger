from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QFormLayout,
    QComboBox, QLineEdit, QDateEdit, QApplication
)
from PySide6.QtCore import Qt, QDate
import db.repository as repo


class TransactionEditWindow(QDialog):
    def __init__(self, txn_id, on_saved_callback):
        super().__init__()
        self.txn_id = txn_id
        self.on_saved = on_saved_callback

        self.setWindowTitle("Edit Transaction")

        txn = repo.get_transaction(txn_id)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Date
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        d = datetime.strptime(txn.date, "%Y-%m-%d").date()
        self.date_edit.setDate(QDate(d.year, d.month, d.day))
        form.addRow("Date:", self.date_edit)

        # Parent category
        self.parent_cmb = QComboBox()
        parents = repo.get_all_categories()
        self.parent_cmb.addItem("(none)", None)
        for p in parents:
            self.parent_cmb.addItem(p.name, p.id)
        if txn.category_id:
            idx = self.parent_cmb.findData(txn.category_id)
            if idx >= 0:
                self.parent_cmb.setCurrentIndex(idx)
        self.parent_cmb.currentIndexChanged.connect(self.load_sub)
        form.addRow("Category:", self.parent_cmb)

        # Subcategory
        self.sub_cmb = QComboBox()
        self.sub_cmb.addItem("(none)", None)
        form.addRow("Subcategory:", self.sub_cmb)
        self.load_sub()

        if txn.subcategory_id:
            sidx = self.sub_cmb.findData(txn.subcategory_id)
            if sidx >= 0:
                self.sub_cmb.setCurrentIndex(sidx)

        # Amount
        self.amount_edit = QLineEdit(str(txn.amount))
        form.addRow("Amount:", self.amount_edit)

        # Note
        self.note_edit = QLineEdit(txn.note or "")
        form.addRow("Note:", self.note_edit)

        layout.addLayout(form)

        # Buttons
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._save)
        layout.addWidget(save_btn)

    def load_sub(self):
        cat_id = self.parent_cmb.currentData()
        self.sub_cmb.clear()
        self.sub_cmb.addItem("(none)", None)

        if cat_id:
            subs = repo.get_subcategories(cat_id)
            for s in subs:
                self.sub_cmb.addItem(s.name, s.id)

    def _save(self):
        parent = self.parent_cmb.currentData()
        sub = self.sub_cmb.currentData()
        amount = float(self.amount_edit.text())
        note = self.note_edit.text()
        date_val = self.date_edit.date().toPython()

        repo.update_transaction(
            self.txn_id,
            date=date_val,
            amount=amount,
            category_id=parent,
            subcategory_id=sub,
            note=note
        )

        QApplication.processEvents()  # ensure refresh triggers

        if self.on_saved:
            self.on_saved(self.txn_id)

        self.close()
