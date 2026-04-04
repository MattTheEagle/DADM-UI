"""Central style constants for the DADM-UI."""

from PySide6.QtWidgets import QFrame, QWidget, QHBoxLayout, QLabel, QPushButton


# ── Button styles ──────────────────────────────────────────────────────────────

BTN_PRIMARY = (
    "QPushButton { background-color: #a0a0e0; color: #111111; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b8b8f0; }"
    "QPushButton:disabled { background-color: #1b1b1b; color: #666666;"
    "border: 1px solid #2b2b2b; }"
)
BTN_SUCCESS = (
    "QPushButton { background-color: #a6e3a1; color: #111111; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #c8e6c4; }"
)
BTN_SECONDARY = (
    "QPushButton { background-color: transparent; color: #a0a0e0;"
    "border: 1px solid #a0a0e0; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #a0a0e020; }"
)
BTN_NEUTRAL = (
    "QPushButton { background-color: transparent; color: #d0d0d0;"
    "border: 1px solid #444444; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #2f2f2f; }"
)
BTN_DANGER = (
    "QPushButton { background-color: transparent; color: #f38ba8;"
    "border: 1px solid #f38ba8; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #f38ba830; }"
)
BTN_GENERATE = (
    "QPushButton { background-color: #a0a0e0; color: #111111; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b8b8f0; }"
    "QPushButton:disabled { background-color: #2b2b2b; color: #666666; }"
)


# ── Separator helpers ──────────────────────────────────────────────────────────

def make_separator(vertical: bool = False) -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.VLine if vertical else QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Plain)
    line.setStyleSheet("color: #2f2f2f;")
    return line


# ── Header builder ─────────────────────────────────────────────────────────────

def build_header(title: str, *buttons: QPushButton) -> QWidget:
    """Return a standard 56px header bar with title and optional right-side buttons."""
    bar = QWidget()
    bar.setFixedHeight(56)
    bar.setStyleSheet("background-color: #1d1d1d;")
    layout = QHBoxLayout(bar)
    layout.setContentsMargins(24, 0, 24, 0)

    lbl = QLabel(title)
    lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #ececec;")
    layout.addWidget(lbl)
    layout.addStretch()

    for i, btn in enumerate(buttons):
        if i > 0:
            layout.addSpacing(8)
        layout.addWidget(btn)

    return bar
