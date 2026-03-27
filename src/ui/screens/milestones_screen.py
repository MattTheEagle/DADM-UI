from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QPlainTextEdit,
)

from ui.styles import BTN_PRIMARY, BTN_GENERATE, BTN_SECONDARY, BTN_DANGER, build_header


class MilestonesScreen(QWidget):
    plan_approved = Signal(str)
    generate_requested = Signal()
    back_to_projektbrief = Signal()
    back_to_boundaries = Signal()
    abort_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        root.addWidget(build_header("Setup — Milestones", abort_btn))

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
        self._generate_btn.setStyleSheet(BTN_GENERATE)
        self._generate_btn.clicked.connect(self.generate_requested)
        bl.addWidget(self._generate_btn)

        self._plan_edit = QPlainTextEdit()
        self._plan_edit.setPlaceholderText("— Noch kein Plan generiert —")
        bl.addWidget(self._plan_edit, stretch=1)

        self._error_label = QLabel()
        self._error_label.setStyleSheet("color: #f38ba8; font-size: 12px;")
        self._error_label.setVisible(False)
        bl.addWidget(self._error_label)

        top_row = QHBoxLayout()
        top_row.addStretch()
        confirm_btn = QPushButton("Plan bestätigen →")
        confirm_btn.setStyleSheet(BTN_PRIMARY)
        confirm_btn.clicked.connect(self._on_confirm)
        top_row.addWidget(confirm_btn)
        bl.addLayout(top_row)

        back_row = QHBoxLayout()
        back_pb = QPushButton("← Projektbrief ändern")
        back_pb.setStyleSheet(BTN_SECONDARY)
        back_pb.clicked.connect(self.back_to_projektbrief)
        back_row.addWidget(back_pb)
        back_row.addStretch()
        back_b = QPushButton("← Boundaries ändern")
        back_b.setStyleSheet(BTN_SECONDARY)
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
