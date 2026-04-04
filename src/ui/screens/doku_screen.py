from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QPlainTextEdit,
)
from PySide6.QtCore import Signal

from ui.styles import BTN_NEUTRAL, BTN_DANGER, build_header, make_separator

_QUADRANT_STYLE = (
    "background-color: #1f1f1f; border: 1px solid #3b3b3b; border-radius: 6px;"
)


def _make_quadrant(phase: str) -> tuple[QWidget, QPlainTextEdit]:
    container = QWidget()
    container.setStyleSheet(_QUADRANT_STYLE)
    layout = QVBoxLayout(container)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(6)

    lbl = QLabel(phase)
    lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #dddddd; margin-bottom: 4px;")
    layout.addWidget(lbl)

    layout.addWidget(make_separator())

    out_view = QPlainTextEdit()
    out_view.setReadOnly(True)
    out_view.setPlaceholderText("— kein Output —")
    layout.addWidget(out_view, stretch=1)

    return container, out_view


class DokuScreen(QWidget):
    back_requested = Signal()
    abort_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._output_views: dict[str, QPlainTextEdit] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        back_btn = QPushButton("← Zurück zum Workflow")
        back_btn.setStyleSheet(BTN_NEUTRAL)
        back_btn.clicked.connect(self.back_requested)
        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        root.addWidget(build_header("Dokumentation", back_btn, abort_btn))

        grid_wrapper = QWidget()
        grid_layout = QVBoxLayout(grid_wrapper)
        grid_layout.setContentsMargins(16, 16, 16, 16)
        grid_layout.setSpacing(12)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(12)

        for phase, row in [("DISCOVER", top_row), ("APPLY", top_row),
                            ("DEPLOY", bottom_row), ("MONITOR", bottom_row)]:
            widget, view = _make_quadrant(phase)
            self._output_views[phase] = view
            row.addWidget(widget)

        grid_layout.addLayout(top_row, stretch=1)
        grid_layout.addLayout(bottom_row, stretch=1)

        root.addWidget(grid_wrapper, stretch=1)

    # ------------------------------------------------------------------ public

    def set_phase_data(self, phase: str, output_text: str) -> None:
        if phase in self._output_views:
            self._output_views[phase].setPlainText(output_text)
