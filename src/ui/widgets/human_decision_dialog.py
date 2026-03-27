from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton,
)
from PySide6.QtCore import Signal

_BTN_PRIMARY = (
    "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b4befe; }"
    "QPushButton:disabled { background-color: #1e1e2e; color: #585b70;"
    "border: 1px solid #313244; }"
)


class HumanDecisionDialog(QDialog):
    decision_submitted = Signal(str)

    def __init__(self, artifact_content: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Human Decision Required")
        self.setMinimumSize(640, 480)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        layout.addWidget(QLabel("Artefakt:"))

        artifact_view = QTextEdit()
        artifact_view.setPlainText(artifact_content)
        artifact_view.setReadOnly(True)
        artifact_view.setMinimumHeight(200)
        layout.addWidget(artifact_view)

        layout.addWidget(QLabel("Deine Entscheidung:"))

        self._input = QTextEdit()
        self._input.setMinimumHeight(100)
        self._input.textChanged.connect(self._update_send_btn)
        layout.addWidget(self._input)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self._send_btn = QPushButton("Sende Entscheidung")
        self._send_btn.setStyleSheet(_BTN_PRIMARY)
        self._send_btn.setEnabled(False)
        self._send_btn.clicked.connect(self._on_send)
        btn_row.addWidget(self._send_btn)
        layout.addLayout(btn_row)

    def _update_send_btn(self) -> None:
        self._send_btn.setEnabled(bool(self._input.toPlainText().strip()))

    def _on_send(self) -> None:
        text = self._input.toPlainText().strip()
        if text:
            self.decision_submitted.emit(text)
            self.accept()
