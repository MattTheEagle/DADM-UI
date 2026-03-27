from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QPlainTextEdit,
)
from PySide6.QtCore import Signal

_BTN_PRIMARY = (
    "QPushButton { background-color: #a6e3a1; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #cdd6f4; }"
)
_BTN_GENERATE = (
    "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b4befe; }"
    "QPushButton:disabled { background-color: #313244; color: #585b70; }"
)
_BTN_SECONDARY = (
    "QPushButton { background-color: transparent; color: #89b4fa;"
    "border: 1px solid #89b4fa; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #89b4fa20; }"
)
_BTN_NEUTRAL = (
    "QPushButton { background-color: transparent; color: #cdd6f4;"
    "border: 1px solid #45475a; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #313244; }"
)
_BTN_DANGER = (
    "QPushButton { background-color: transparent; color: #f38ba8;"
    "border: 1px solid #f38ba8; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #f38ba830; }"
)


class MilestonesScreen(QWidget):
    plan_approved = Signal(str)
    plan_revision_requested = Signal()
    generate_requested = Signal()
    back_to_projektbrief = Signal()
    back_to_boundaries = Signal()
    abort_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # header
        header = QWidget()
        header.setFixedHeight(56)
        header.setStyleSheet("background-color: #181825;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        title = QLabel("Setup — Milestones")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        hl.addWidget(title)
        hl.addStretch()
        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(_BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        hl.addWidget(abort_btn)
        root.addWidget(header)

        # body
        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(40, 24, 40, 24)
        bl.setSpacing(16)

        hint = QLabel(
            "Claude generiert den Milestone-Plan aus Projektbrief und Boundaries. "
            "Der Plan kann vor der Bestätigung bearbeitet werden."
        )
        hint.setStyleSheet("color: #a6adc8; font-size: 12px;")
        hint.setWordWrap(True)
        bl.addWidget(hint)

        self._generate_btn = QPushButton("Generiere Plan →")
        self._generate_btn.setStyleSheet(_BTN_GENERATE)
        self._generate_btn.clicked.connect(self.generate_requested)
        bl.addWidget(self._generate_btn)

        self._plan_edit = QPlainTextEdit()
        self._plan_edit.setPlaceholderText("— Noch kein Plan generiert —")
        bl.addWidget(self._plan_edit, stretch=1)

        self._error_label = QLabel()
        self._error_label.setStyleSheet("color: #f38ba8; font-size: 12px;")
        self._error_label.setVisible(False)
        bl.addWidget(self._error_label)

        # primary actions
        top_row = QHBoxLayout()
        revise_btn = QPushButton("Plan ändern")
        revise_btn.setStyleSheet(_BTN_NEUTRAL)
        revise_btn.clicked.connect(self.plan_revision_requested)
        top_row.addWidget(revise_btn)
        top_row.addStretch()
        confirm_btn = QPushButton("Plan bestätigen →")
        confirm_btn.setStyleSheet(_BTN_PRIMARY)
        confirm_btn.clicked.connect(self._on_confirm)
        top_row.addWidget(confirm_btn)
        bl.addLayout(top_row)

        # back navigation
        back_row = QHBoxLayout()
        back_pb = QPushButton("← Projektbrief ändern")
        back_pb.setStyleSheet(_BTN_SECONDARY)
        back_pb.clicked.connect(self.back_to_projektbrief)
        back_row.addWidget(back_pb)
        back_row.addStretch()
        back_b = QPushButton("← Boundaries ändern")
        back_b.setStyleSheet(_BTN_SECONDARY)
        back_b.clicked.connect(self.back_to_boundaries)
        back_row.addWidget(back_b)
        bl.addLayout(back_row)

        root.addWidget(body, stretch=1)

    # ----------------------------------------------------------------- public

    def set_plan(self, text: str) -> None:
        self._plan_edit.setPlainText(text)

    def get_plan(self) -> str:
        return self._plan_edit.toPlainText().strip()

    def clear_plan(self) -> None:
        self._plan_edit.setPlainText("")
        self._error_label.setVisible(False)

    def append_plan(self, line: str) -> None:
        self._plan_edit.appendPlainText(line)

    def set_running(self, running: bool) -> None:
        self._generate_btn.setEnabled(not running)
        self._plan_edit.setReadOnly(running)
        if not running:
            self._error_label.setVisible(False)

    def set_error(self, msg: str) -> None:
        self._error_label.setText(msg)
        self._error_label.setVisible(True)

    # ----------------------------------------------------------------- private

    def _on_confirm(self) -> None:
        self.plan_approved.emit(self.get_plan())
