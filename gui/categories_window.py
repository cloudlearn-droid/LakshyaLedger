# gui/categories_window.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QTreeWidget, QTreeWidgetItem, QMessageBox, QHBoxLayout
)
from PySide6.QtCore import Qt
import db.repository as repo


class CategoriesWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Manage Categories - LakshyaLedger")
        self.resize(420, 520)
        layout = QVBoxLayout()

        header = QLabel("Categories (Parent → Subcategory)")
        header.setStyleSheet("font-weight: bold;")
        layout.addWidget(header)

        # Tree view
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Category / Subcategory"])
        layout.addWidget(self.tree)

        # Add inputs
        add_layout = QHBoxLayout()
        self.new_parent = QLineEdit()
        self.new_parent.setPlaceholderText("New parent category")
        add_parent_btn = QPushButton("Add Parent")
        add_parent_btn.clicked.connect(self.add_parent)
        add_layout.addWidget(self.new_parent)
        add_layout.addWidget(add_parent_btn)
        layout.addLayout(add_layout)

        sub_layout = QHBoxLayout()
        self.new_sub = QLineEdit()
        self.new_sub.setPlaceholderText(
            "New subcategory (create under selected parent)")
        add_sub_btn = QPushButton("Add Subcategory")
        add_sub_btn.clicked.connect(self.add_sub)
        sub_layout.addWidget(self.new_sub)
        sub_layout.addWidget(add_sub_btn)
        layout.addLayout(sub_layout)

        del_btn = QPushButton("Delete Selected")
        del_btn.clicked.connect(self.delete_selected)
        layout.addWidget(del_btn)

        self.setLayout(layout)
        self.reload_tree()

    def reload_tree(self):
        self.tree.clear()
        parents = repo.get_parent_categories(None)
        for p in parents:
            parent_item = QTreeWidgetItem([p.name])
            parent_item.setData(0, Qt.UserRole, ("parent", p.id))
            subs = repo.get_subcategories_by_parent(p.id)
            for s in subs:
                child_item = QTreeWidgetItem([s.name])
                child_item.setData(0, Qt.UserRole, ("sub", s.id))
                parent_item.addChild(child_item)
            self.tree.addTopLevelItem(parent_item)
            parent_item.setExpanded(True)

    def add_parent(self):
        name = self.new_parent.text().strip()
        if not name:
            return
        try:
            repo.add_category(name)
            self.new_parent.clear()
            self.reload_tree()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def add_sub(self):
        name = self.new_sub.text().strip()
        if not name:
            return
        sel = self.tree.currentItem()
        if not sel:
            QMessageBox.warning(
                self, "Select parent", "Select a parent category in the list to add a subcategory.")
            return
        dtype, did = sel.data(0, Qt.UserRole)
        if dtype == "sub":
            parent = sel.parent()
            if parent:
                parent_id = parent.data(0, Qt.UserRole)[1]
                parent_name = parent.text(0)
            else:
                QMessageBox.warning(self, "Error", "Cannot determine parent.")
                return
        else:
            parent_id = did
            parent_name = sel.text(0)

        try:
            repo.add_subcategory(parent_id, name)
            self.new_sub.clear()
            self.reload_tree()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def delete_selected(self):
        sel = self.tree.currentItem()
        if not sel:
            return
        dtype, did = sel.data(0, Qt.UserRole)
        if dtype == "parent":
            # check subcategories
            subs = repo.get_subcategories_by_parent(did)
            if subs and len(subs) > 0:
                QMessageBox.warning(
                    self, "Can't delete", "Parent has subcategories. Delete them first.")
                return
            repo.delete_category(did)
            self.reload_tree()
        else:
            # sub delete
            # check transactions referencing sub
            # repository delete_subcategory will check transactions
            ok = repo.delete_subcategory(did)
            if not ok:
                QMessageBox.warning(
                    self, "Can't delete", "Subcategory has transactions or could not be deleted.")
            self.reload_tree()
