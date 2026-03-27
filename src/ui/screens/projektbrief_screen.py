from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QPlainTextEdit, QScrollArea, QFrame,
)
from PySide6.QtCore import Qt, Signal

# (key, display label, multiline)
_FIELDS: list[tuple[str, str, bool]] = [
    ("name",      "Projektname *",                     False),
    ("goal",      "Ziel (ein Satz) *",                 False),
    ("end_state", "Messbarer Endzustand *",             True),
    ("tech",      "Technologien / Umgebung *",          False),
    ("timeframe", "Zeitrahmen *",                       False),
    ("non_goals", "Nicht-Ziele *",                      True),
]

_BTN_PRIMARY = (
    "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b4befe; }"
    "QPushButton:disabled { background-color: #1e1e2e; color: #585b70;"
    "border: 1px solid #313244; }"
)
_BTN_DANGER = (
    "QPushButton { background-color: transparent; color: #f38ba8;"
    "border: 1px solid #f38ba8; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #f38ba830; }"
)


class ProjektbriefScreen(QWidget):
    boundaries_step_requested = Signal(dict)
    abort_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._widgets: dict[str, QLineEdit | QPlainTextEdit] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # header
        header = QWidget()
        header.setFixedHeight(56)
        header.setStyleSheet("background-color: #181825;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        title = QLabel("Setup — Projektbrief")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        hl.addWidget(title)
        hl.addStretch()
        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(_BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        hl.addWidget(abort_btn)
        root.addWidget(header)

        # scrollable form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        form_widget = QWidget()
        form = QVBoxLayout(form_widget)
        form.setContentsMargins(40, 24, 40, 24)
        form.setSpacing(16)

        hint = QLabel(
            "Fülle alle Pflichtfelder aus. Optionaler Zusatzkontext kann in "
            "<code>context/*.md</code> abgelegt werden."
        )
        hint.setStyleSheet("color: #a6adc8; font-size: 12px;")
        hint.setWordWrap(True)
        form.addWidget(hint)

        for key, label, multiline in _FIELDS:
            lbl = QLabel(label)
            lbl.setStyleSheet("font-size: 13px; color: #a6adc8;")
            form.addWidget(lbl)
            if multiline:
                widget: QLineEdit | QPlainTextEdit = QPlainTextEdit()
                widget.setFixedHeight(80)
                widget.textChanged.connect(self._update_next_btn)
            else:
                widget = QLineEdit()
                widget.textChanged.connect(self._update_next_btn)
            self._widgets[key] = widget
            form.addWidget(widget)

        form.addSpacing(8)

        self._next_btn = QPushButton("Boundaries festlegen →")
        self._next_btn.setStyleSheet(_BTN_PRIMARY)
        self._next_btn.setEnabled(False)
        self._next_btn.clicked.connect(self._on_next)
        form.addWidget(self._next_btn, alignment=Qt.AlignmentFlag.AlignRight)

        form.addStretch()
        scroll.setWidget(form_widget)
        root.addWidget(scroll, stretch=1)

    # ----------------------------------------------------------------- public

    def populate(self, data: dict) -> None:
        for key, widget in self._widgets.items():
            value = data.get(key, "")
            if isinstance(widget, QPlainTextEdit):
                widget.setPlainText(value)
            else:
                widget.setText(value)

    def get_data(self) -> dict:
        result = {}
        for key, widget in self._widgets.items():
            if isinstance(widget, QPlainTextEdit):
                result[key] = widget.toPlainText().strip()
            else:
                result[key] = widget.text().strip()
        return result

    # ----------------------------------------------------------------- private

    def _update_next_btn(self) -> None:
        all_filled = all(
            (w.toPlainText().strip() if isinstance(w, QPlainTextEdit) else w.text().strip())
            for w in self._widgets.values()
        )
        self._next_btn.setEnabled(all_filled)

    def _on_next(self) -> None:
        self.boundaries_step_requested.emit(self.get_data())
