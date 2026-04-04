from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QPlainTextEdit,
)

from ui.styles import BTN_PRIMARY, BTN_DANGER, BTN_NEUTRAL, build_header, make_separator

_NORMAL_PLACEHOLDER = (
    "Wie lautet deine Idee?\n"
    "Welches Problem soll sie lösen?\n"
    "Hast du bereits konkrete Vorstellungen zur Umsetzung?"
)

_ADVANCED_PLACEHOLDER = (
    "Projektname:\n"
    "Ziel (ein Satz):\n"
    "Messbarer Endzustand:\n"
    "Technologien / Umgebung:\n"
    "Zeitrahmen:\n"
    "Nicht-Ziele:\n"
    "\n"
    "Erlaubte Änderungsbereiche:\n"
    "Verbotene Bereiche:\n"
    "Dependency-Änderungen erlaubt?\n"
    "Netzwerkzugriff erlaubt?\n"
    "Pflichtbeweise:\n"
    "Bevorzugte Milestone-Größe:"
)


class SetupScreen(QWidget):
    send_requested = Signal(str)
    setup_confirmed = Signal(str)   # emits last KI output block
    abort_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._first_send = True

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        root.addWidget(build_header("Milestone Setup", abort_btn))
        root.addWidget(make_separator())

        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(40, 24, 40, 24)
        bl.setSpacing(12)

        output_lbl = QLabel("Letzte KI-Ausgabe")
        output_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #b9b9b9;")
        bl.addWidget(output_lbl)

        self._output_view = QPlainTextEdit()
        self._output_view.setReadOnly(True)
        self._output_view.setMinimumHeight(320)
        bl.addWidget(self._output_view, stretch=1)

        input_lbl = QLabel("Eingabe")
        input_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #b9b9b9;")
        bl.addWidget(input_lbl)

        self._input_view = QPlainTextEdit()
        self._input_view.setMinimumHeight(96)
        self._input_view.setMaximumHeight(160)
        self._input_view.setPlaceholderText("Deine Antwort …")
        bl.addWidget(self._input_view)

        action_row = QHBoxLayout()
        self._send_btn = QPushButton("Senden →")
        self._send_btn.setStyleSheet(BTN_NEUTRAL)
        self._send_btn.clicked.connect(self._on_send)
        action_row.addWidget(self._send_btn)
        action_row.addStretch()

        self._confirm_btn = QPushButton("Setup bestätigen →")
        self._confirm_btn.setStyleSheet(BTN_PRIMARY)
        self._confirm_btn.setEnabled(False)
        self._confirm_btn.clicked.connect(self._on_confirm)
        action_row.addWidget(self._confirm_btn)
        bl.addLayout(action_row)

        root.addWidget(body, stretch=1)

    # ----------------------------------------------------------------- public

    def init_for_mode(self, input_mode: str) -> None:
        """Reset screen and set placeholder text based on input mode."""
        self._first_send = True
        placeholder = _NORMAL_PLACEHOLDER if input_mode == "Normal" else _ADVANCED_PLACEHOLDER
        self._output_view.setPlaceholderText(placeholder)
        self._output_view.setPlainText("")
        self._input_view.setPlainText("")
        self._confirm_btn.setEnabled(False)
        self._send_btn.setEnabled(True)
        self._input_view.setReadOnly(False)

    def append_output(self, line: str) -> None:
        self._output_view.appendPlainText(line)

    def set_output(self, text: str) -> None:
        self._output_view.setPlainText(text)

    def clear_output(self) -> None:
        self._output_view.setPlainText("")

    def get_output(self) -> str:
        return self._output_view.toPlainText()

    def enable_confirm(self) -> None:
        """Called by MainWindow after a KI run finishes — allows user to confirm."""
        self._confirm_btn.setEnabled(True)

    def set_confirm_enabled(self, enabled: bool) -> None:
        self._confirm_btn.setEnabled(enabled)

    def set_running(self, running: bool) -> None:
        self._send_btn.setEnabled(not running)
        self._input_view.setReadOnly(running)
        if running:
            self._confirm_btn.setEnabled(False)

    def is_first_send(self) -> bool:
        return self._first_send

    def mark_sent(self) -> None:
        self._first_send = False

    # ----------------------------------------------------------------- private

    def _on_send(self) -> None:
        text = self._input_view.toPlainText().strip()
        if not text:
            return
        self._input_view.setPlainText("")
        self._confirm_btn.setEnabled(False)
        self.send_requested.emit(text)

    def _on_confirm(self) -> None:
        self.setup_confirmed.emit(self.get_output())
