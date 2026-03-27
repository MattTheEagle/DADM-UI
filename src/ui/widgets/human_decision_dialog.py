from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton,
    QRadioButton, QButtonGroup,
)
from PySide6.QtCore import Signal

_BTN_PRIMARY = (
    "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b4befe; }"
    "QPushButton:disabled { background-color: #1e1e2e; color: #585b70;"
    "border: 1px solid #313244; }"
)

_OPTIONS = ["approve", "reject", "modify", "defer"]


class HumanDecisionDialog(QDialog):
    decision_submitted = Signal(str, str)   # (decision, notes) — approve/reject/modify
    deferred = Signal(str)                  # (notes) — defer, dialog stays open

    def __init__(self, artifact_content: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Human Decision Required")
        self.setMinimumSize(640, 520)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        layout.addWidget(QLabel("Artefakt:"))

        artifact_view = QTextEdit()
        artifact_view.setPlainText(artifact_content)
        artifact_view.setReadOnly(True)
        artifact_view.setMinimumHeight(200)
        layout.addWidget(artifact_view)

        layout.addWidget(QLabel("Entscheidung:"))

        self._button_group = QButtonGroup(self)
        option_row = QHBoxLayout()
        for i, option in enumerate(_OPTIONS):
            btn = QRadioButton(option)
            self._button_group.addButton(btn, i)
            option_row.addWidget(btn)
        option_row.addStretch()
        layout.addLayout(option_row)
        self._button_group.buttonClicked.connect(self._update_send_btn)

        layout.addWidget(QLabel("Notizen:"))

        self._notes_input = QTextEdit()
        self._notes_input.setMinimumHeight(80)
        layout.addWidget(self._notes_input)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self._send_btn = QPushButton("Sende Entscheidung")
        self._send_btn.setStyleSheet(_BTN_PRIMARY)
        self._send_btn.setEnabled(False)
        self._send_btn.clicked.connect(self._on_send)
        btn_row.addWidget(self._send_btn)
        layout.addLayout(btn_row)

    def _update_send_btn(self) -> None:
        self._send_btn.setEnabled(self._button_group.checkedButton() is not None)

    def _on_send(self) -> None:
        checked = self._button_group.checkedButton()
        if not checked:
            return
        decision = checked.text()
        notes = self._notes_input.toPlainText().strip()
        if decision == "defer":
            self.deferred.emit(notes)
        else:
            self.decision_submitted.emit(decision, notes)
            self.accept()
