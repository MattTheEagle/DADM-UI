from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QPushButton

from ui.styles import BTN_PRIMARY, BTN_DANGER, build_header
from ui.widgets.form_screen import FormScreen


class ProjektbriefScreen(FormScreen):
    boundaries_step_requested = Signal(dict)
    abort_requested = Signal()

    _FIELDS = [
        ("name",      "Projektname *",           False),
        ("goal",      "Ziel (ein Satz) *",        False),
        ("end_state", "Messbarer Endzustand *",   True),
        ("tech",      "Technologien / Umgebung *", False),
        ("timeframe", "Zeitrahmen *",              False),
        ("non_goals", "Nicht-Ziele *",             True),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        from PySide6.QtWidgets import QVBoxLayout, QLabel

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        root.addWidget(build_header("Setup — Projektbrief", abort_btn))

        scroll, form = self._build_scroll_body()

        hint = QLabel(
            "Fülle alle Pflichtfelder aus. Optionaler Zusatzkontext kann in "
            "<code>context/*.md</code> abgelegt werden."
        )
        hint.setStyleSheet("color: #a6adc8; font-size: 12px;")
        hint.setWordWrap(True)
        form.addWidget(hint)

        self._add_fields(form)

        form.addSpacing(8)
        self._next_btn = QPushButton("Boundaries festlegen →")
        self._next_btn.setStyleSheet(BTN_PRIMARY)
        self._next_btn.setEnabled(False)
        self._next_btn.clicked.connect(self._on_next)
        form.addWidget(self._next_btn, alignment=Qt.AlignmentFlag.AlignRight)

        form.addStretch()
        root.addWidget(scroll, stretch=1)

    def _on_next(self) -> None:
        self.boundaries_step_requested.emit(self.get_data())
