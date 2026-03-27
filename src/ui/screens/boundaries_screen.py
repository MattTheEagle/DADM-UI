from PySide6.QtCore import Signal
from PySide6.QtWidgets import QPushButton, QHBoxLayout

from ui.styles import BTN_PRIMARY, BTN_SECONDARY, BTN_DANGER, build_header
from ui.widgets.form_screen import FormScreen


class BoundariesScreen(FormScreen):
    setup_completed = Signal(dict)
    back_to_projektbrief = Signal()
    abort_requested = Signal()

    _FIELDS = [
        ("may_change",     "Erlaubte Änderungsbereiche *",    True),
        ("off_limits",     "Verbotene Bereiche *",             True),
        ("dependencies",   "Dependency-Änderungen erlaubt? *", False),
        ("network",        "Netzwerkzugriff erlaubt? *",       False),
        ("proofs",         "Pflichtbeweise *",                  True),
        ("milestone_size", "Bevorzugte Milestone-Größe *",     False),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        from PySide6.QtWidgets import QVBoxLayout

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        root.addWidget(build_header("Setup — Boundaries", abort_btn))

        scroll, form = self._build_scroll_body()

        self._add_fields(form)

        form.addSpacing(8)

        btn_row = QHBoxLayout()
        back_btn = QPushButton("← Projektbrief ändern")
        back_btn.setStyleSheet(BTN_SECONDARY)
        back_btn.clicked.connect(self.back_to_projektbrief)
        btn_row.addWidget(back_btn)
        btn_row.addStretch()
        self._next_btn = QPushButton("Erstelle Milestone Plan →")
        self._next_btn.setStyleSheet(BTN_PRIMARY)
        self._next_btn.setEnabled(False)
        self._next_btn.clicked.connect(self._on_next)
        btn_row.addWidget(self._next_btn)
        form.addLayout(btn_row)

        form.addStretch()
        root.addWidget(scroll, stretch=1)

    def _on_next(self) -> None:
        self.setup_completed.emit(self.get_data())
