"""Central style constants for the DADM-UI (Catppuccin Mocha theme)."""

from PySide6.QtWidgets import QFrame, QWidget, QHBoxLayout, QLabel, QPushButton


# ── Button styles ──────────────────────────────────────────────────────────────

BTN_PRIMARY = (
    "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b4befe; }"
    "QPushButton:disabled { background-color: #1e1e2e; color: #585b70;"
    "border: 1px solid #313244; }"
)
BTN_SUCCESS = (
    "QPushButton { background-color: #a6e3a1; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #cdd6f4; }"
)
BTN_SECONDARY = (
    "QPushButton { background-color: transparent; color: #89b4fa;"
    "border: 1px solid #89b4fa; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #89b4fa20; }"
)
BTN_NEUTRAL = (
    "QPushButton { background-color: transparent; color: #cdd6f4;"
    "border: 1px solid #45475a; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #313244; }"
)
BTN_DANGER = (
    "QPushButton { background-color: transparent; color: #f38ba8;"
    "border: 1px solid #f38ba8; border-radius: 4px; padding: 6px 14px; }"
    "QPushButton:hover { background-color: #f38ba830; }"
)
BTN_GENERATE = (
    "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
    "border: none; border-radius: 4px; padding: 8px 14px; }"
    "QPushButton:hover { background-color: #b4befe; }"
    "QPushButton:disabled { background-color: #313244; color: #585b70; }"
)


# ── Separator helpers ──────────────────────────────────────────────────────────

def make_separator(vertical: bool = False) -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.VLine if vertical else QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Plain)
    line.setStyleSheet("color: #313244;")
    return line


# ── Header builder ─────────────────────────────────────────────────────────────

def build_header(title: str, *buttons: QPushButton) -> QWidget:
    """Return a standard 56px header bar with title and optional right-side buttons."""
    bar = QWidget()
    bar.setFixedHeight(56)
    bar.setStyleSheet("background-color: #181825;")
    layout = QHBoxLayout(bar)
    layout.setContentsMargins(24, 0, 24, 0)

    lbl = QLabel(title)
    lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #cdd6f4;")
    layout.addWidget(lbl)
    layout.addStretch()

    for i, btn in enumerate(buttons):
        if i > 0:
            layout.addSpacing(8)
        layout.addWidget(btn)

    return bar
