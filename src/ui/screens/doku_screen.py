from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QPlainTextEdit, QScrollArea, QFrame,
)
from PySide6.QtCore import Signal

_PHASES = ["DISCOVER", "APPLY", "DEPLOY", "MONITOR"]

_BTN_NEUTRAL = (
    "QPushButton { background-color: transparent; color: #cdd6f4;"
    "border: 1px solid #45475a; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #313244; }"
)


def _h_line() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setFrameShadow(QFrame.Shadow.Plain)
    f.setStyleSheet("color: #313244; margin: 8px 0;")
    return f


class DokuScreen(QWidget):
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._input_views: dict[str, QPlainTextEdit] = {}
        self._output_views: dict[str, QPlainTextEdit] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(40, 24, 40, 24)
        bl.setSpacing(8)

        for i, phase in enumerate(_PHASES):
            phase_lbl = QLabel(phase)
            phase_lbl.setStyleSheet(
                "font-size: 14px; font-weight: bold; color: #89b4fa; margin-top: 8px;"
            )
            bl.addWidget(phase_lbl)

            in_lbl = QLabel("Input")
            in_lbl.setStyleSheet("font-size: 12px; color: #6c7086;")
            bl.addWidget(in_lbl)

            in_view = QPlainTextEdit()
            in_view.setReadOnly(True)
            in_view.setFixedHeight(90)
            in_view.setPlaceholderText("— kein Input —")
            bl.addWidget(in_view)
            self._input_views[phase] = in_view

            out_lbl = QLabel("Output")
            out_lbl.setStyleSheet("font-size: 12px; color: #6c7086;")
            bl.addWidget(out_lbl)

            out_view = QPlainTextEdit()
            out_view.setReadOnly(True)
            out_view.setFixedHeight(90)
            out_view.setPlaceholderText("— kein Output —")
            bl.addWidget(out_view)
            self._output_views[phase] = out_view

            if i < len(_PHASES) - 1:
                bl.addWidget(_h_line())

        bl.addStretch()
        scroll.setWidget(body)
        root.addWidget(scroll, stretch=1)

    # ------------------------------------------------------------------ build

    def _build_header(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(56)
        bar.setStyleSheet("background-color: #181825;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 0, 24, 0)
        title = QLabel("Dokumentation")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        layout.addStretch()
        back_btn = QPushButton("← Zurück zum Workflow")
        back_btn.setStyleSheet(_BTN_NEUTRAL)
        back_btn.clicked.connect(self.back_requested)
        layout.addWidget(back_btn)
        return bar

    # ------------------------------------------------------------------ public

    def set_phase_data(self, phase: str, input_text: str, output_text: str) -> None:
        if phase in self._input_views:
            self._input_views[phase].setPlainText(input_text)
            self._output_views[phase].setPlainText(output_text)
