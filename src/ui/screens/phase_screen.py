from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QPlainTextEdit, QFrame,
)
from PySide6.QtCore import Qt, Signal

_BTN_PRIMARY = (
    "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b4befe; }"
)
_BTN_SUCCESS = (
    "QPushButton { background-color: #a6e3a1; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #cdd6f4; }"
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


def _h_separator() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Plain)
    line.setStyleSheet("color: #313244;")
    return line


class PhaseScreen(QWidget):
    output_approved = Signal()
    next_milestone_requested = Signal()   # MONITOR only
    doku_requested = Signal()
    abort_requested = Signal()
    stop_requested = Signal()

    def __init__(self, phase_name: str, parent=None):
        super().__init__(parent)
        self._phase_name = phase_name
        self._is_monitor = phase_name == "MONITOR"
        self._completion_widget: QWidget | None = None
        self._output_btn: QPushButton | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(_h_separator())
        root.addWidget(self._build_body(), stretch=1)

    # ------------------------------------------------------------------ build

    def _build_header(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(56)
        bar.setStyleSheet("background-color: #181825;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 0, 24, 0)

        title = QLabel(self._phase_name)
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #89b4fa;")
        layout.addWidget(title)
        layout.addStretch()

        doku_btn = QPushButton("Zeige Doku")
        doku_btn.setStyleSheet(_BTN_NEUTRAL)
        doku_btn.clicked.connect(self.doku_requested)
        layout.addWidget(doku_btn)

        layout.addSpacing(8)

        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(_BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        layout.addWidget(abort_btn)

        return bar

    def _build_body(self) -> QWidget:
        body = QWidget()
        layout = QVBoxLayout(body)
        layout.setContentsMargins(40, 24, 40, 24)
        layout.setSpacing(12)

        self._stop_btn = QPushButton("■ Stopp")
        self._stop_btn.setStyleSheet(_BTN_DANGER)
        self._stop_btn.setVisible(False)
        self._stop_btn.clicked.connect(self._on_stop_clicked)
        layout.addWidget(self._stop_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        # Output section
        output_lbl = QLabel("Output")
        output_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #a6adc8;")
        layout.addWidget(output_lbl)

        self._output_view = QPlainTextEdit()
        self._output_view.setReadOnly(True)
        self._output_view.setMinimumHeight(140)
        self._output_view.setPlaceholderText("— Kein Output vorhanden —")
        layout.addWidget(self._output_view)

        self._error_label = QLabel()
        self._error_label.setStyleSheet("color: #f38ba8; font-size: 12px;")
        self._error_label.setVisible(False)
        layout.addWidget(self._error_label)

        if self._is_monitor:
            hint = QLabel("Beendet Milestone")
            hint.setStyleSheet("font-size: 12px; color: #f9e2af;")
            layout.addWidget(hint)

        self._output_btn = QPushButton("Output bestätigen →")
        self._output_btn.setStyleSheet(_BTN_PRIMARY)
        self._output_btn.clicked.connect(self._on_output_clicked)
        layout.addWidget(self._output_btn, alignment=Qt.AlignmentFlag.AlignRight)

        if self._is_monitor:
            self._completion_widget = self._build_completion_widget()
            self._completion_widget.setVisible(False)
            layout.addWidget(self._completion_widget)

        layout.addStretch()
        return body

    def _build_completion_widget(self) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background-color: #1e2030; border-radius: 6px; padding: 4px;")
        layout = QVBoxLayout(w)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)

        done_lbl = QLabel("Milestone abgeschlossen")
        done_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #a6e3a1;")
        layout.addWidget(done_lbl)

        self._next_btn = QPushButton("Nächsten Milestone starten →")
        self._next_btn.setStyleSheet(_BTN_SUCCESS)
        self._next_btn.clicked.connect(self.next_milestone_requested)
        self._next_btn.setVisible(False)
        layout.addWidget(self._next_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        self._done_lbl = QLabel("Workflow abgeschlossen")
        self._done_lbl.setStyleSheet("font-size: 13px; color: #6c7086;")
        self._done_lbl.setVisible(False)
        layout.addWidget(self._done_lbl)

        return w

    # ----------------------------------------------------------------- public

    def set_output(self, text: str) -> None:
        self._output_view.setPlainText(text)

    def append_output(self, line: str) -> None:
        self._output_view.appendPlainText(line)

    def get_output(self) -> str:
        return self._output_view.toPlainText()

    def set_running(self, running: bool) -> None:
        self._stop_btn.setVisible(running)
        if self._output_btn:
            self._output_btn.setEnabled(not running)
        if not running:
            self._error_label.setVisible(False)

    def set_error(self, exit_code: int) -> None:
        self._error_label.setText(f"Fehler: Claude beendet mit Exit-Code {exit_code}")
        self._error_label.setVisible(True)

    def show_completion(self, has_more: bool) -> None:
        """MONITOR only. Hide output button, show completion widget."""
        if not self._is_monitor:
            return
        if self._output_btn:
            self._output_btn.setVisible(False)
        if self._completion_widget:
            self._completion_widget.setVisible(True)
            self._next_btn.setVisible(has_more)
            self._done_lbl.setVisible(not has_more)

    def reset(self) -> None:
        """Restore screen to initial state (called on ABORT or new milestone)."""
        self._output_view.setPlainText("")
        self.set_running(False)
        if self._output_btn:
            self._output_btn.setVisible(True)
        if self._completion_widget:
            self._completion_widget.setVisible(False)

    # ----------------------------------------------------------------- private

    def _on_output_clicked(self) -> None:
        self.output_approved.emit()

    def _on_stop_clicked(self) -> None:
        self.stop_requested.emit()
