# gui/charts_panel.py

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from datetime import date
import db.repository as repo


class ChartsPanel(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()
        self.reload_charts()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("Charts")
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title)

        # Monthly chart
        self.monthly_fig = Figure(figsize=(6, 4), facecolor="#2b2b2b")
        self.monthly_canvas = FigureCanvas(self.monthly_fig)
        self.monthly_canvas.setMinimumHeight(260)
        layout.addWidget(self.monthly_canvas)

        # Yearly chart
        self.yearly_fig = Figure(figsize=(6, 4), facecolor="#2b2b2b")
        self.yearly_canvas = FigureCanvas(self.yearly_fig)
        self.yearly_canvas.setMinimumHeight(260)
        layout.addWidget(self.yearly_canvas)

    # ---------------- Reload ----------------

    def reload_charts(self):
        today = date.today()
        self._build_monthly_pie(today.year, today.month)
        self._build_yearly_pie(today.year)

    # ---------------- Monthly ----------------

    def _build_monthly_pie(self, year, month):
        self.monthly_fig.clear()
        ax = self.monthly_fig.add_subplot(111)

        data = repo.get_expense_by_category_month(year, month)
        if not data:
            ax.text(0.5, 0.5, "No monthly data",
                    ha="center", va="center", color="white")
            self.monthly_canvas.draw()
            return

        labels = [k for k, v in data]
        values = [v for k, v in data]

        ax.pie(
            values,
            labels=None,
            autopct="%1.1f%%",
            startangle=140,
            textprops={"color": "white"},
        )

        ax.legend(
            labels,
            loc="center left",
            bbox_to_anchor=(1.0, 0.5),
            labelcolor="white",
        )

        ax.set_title(
            f"Monthly Expense — {year}-{month:02d}",
            fontsize=10,
            pad=8
        )

        self.monthly_fig.tight_layout()
        self.monthly_canvas.draw()

    # ---------------- Yearly ----------------

    def _build_yearly_pie(self, year):
        self.yearly_fig.clear()
        ax = self.yearly_fig.add_subplot(111)

        data = repo.get_expense_by_category_year(year)
        if not data:
            ax.text(0.5, 0.5, "No yearly data",
                    ha="center", va="center", color="white")
            self.yearly_canvas.draw()
            return

        labels = [k for k, v in data]
        values = [v for k, v in data]

        ax.pie(
            values,
            labels=None,
            autopct="%1.1f%%",
            startangle=140,
            textprops={"color": "white"},
        )

        ax.legend(
            labels,
            loc="center left",
            bbox_to_anchor=(1.0, 0.5),
            labelcolor="white",
        )

        ax.set_title(
            f"Yearly Expense — {year}",
            fontsize=10,
            pad=8
        )

        self.yearly_fig.tight_layout()
        self.yearly_canvas.draw()
