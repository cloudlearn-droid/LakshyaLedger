# gui/collapsible_section.py
from PySide6.QtWidgets import QWidget, QVBoxLayout, QToolButton, QSizePolicy, QFrame
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property


class CollapsibleSection(QWidget):
    """
    Simple collapsible section widget.
    Usage:
        sec = CollapsibleSection("Filters")
        sec.setContentWidget(your_widget)
    """

    def __init__(self, title: str = "", parent=None):
        super().__init__(parent)
        self.toggle_button = QToolButton(
            text=title, checkable=True, checked=False)
        self.toggle_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.toggle_button.setArrowType(Qt.RightArrow)
        self.toggle_button.clicked.connect(self.on_toggle)

        self.header = self.toggle_button

        self.content_area = QFrame()
        self.content_area.setMaximumHeight(0)
        self.content_area.setMinimumHeight(0)
        self.content_area.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)

        self._content_layout = QVBoxLayout(self.content_area)
        self._content_layout.setContentsMargins(0, 0, 0, 0)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.header)
        layout.addWidget(self.content_area)

        self._animation = QPropertyAnimation(
            self.content_area, b"maximumHeight", self)
        self._animation.setDuration(180)
        self._animation.setEasingCurve(QEasingCurve.InOutCubic)

    def setContentWidget(self, widget):
        # Clear any previous
        while self._content_layout.count():
            item = self._content_layout.takeAt(0)
            if item.widget():
                item.widget().setParent(None)
        self._content_layout.addWidget(widget)
        widget.setParent(self.content_area)

        # measure expanded height
        widget.adjustSize()
        self._content_height = widget.sizeHint().height()

    def on_toggle(self, checked):
        if checked:
            self.toggle_button.setArrowType(Qt.DownArrow)
            start = self.content_area.maximumHeight()
            end = self._content_height if getattr(
                self, "_content_height", 200) else 200
        else:
            self.toggle_button.setArrowType(Qt.RightArrow)
            start = self.content_area.maximumHeight()
            end = 0
        self._animation.stop()
        self._animation.setStartValue(start)
        self._animation.setEndValue(end)
        self._animation.start()
