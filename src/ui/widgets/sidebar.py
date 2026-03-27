from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

NAV_ITEMS: list[tuple[str, str]] = [
    ("start", "Start"),
    ("projektbrief", "Projektbrief"),
    ("boundaries", "Boundaries"),
    ("milestones", "Milestones"),
    ("discover", "Discover"),
    ("apply", "Apply"),
    ("deploy", "Deploy"),
    ("monitor", "Monitor"),
    ("doku", "Doku"),
]

_STYLE_ACTIVE = (
    "color: #cdd6f4; font-size: 13px; font-weight: bold;"
    "background-color: #313244; border-left: 3px solid #89b4fa;"
    "padding: 10px 8px 10px 13px;"
)
_STYLE_INACTIVE = (
    "color: #6c7086; font-size: 13px; font-weight: normal;"
    "background-color: transparent; border-left: 3px solid transparent;"
    "padding: 10px 8px 10px 13px;"
)


class Sidebar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(160)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("DAD-M")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "font-size: 14px; font-weight: bold; padding: 16px 8px;"
            "color: #89b4fa; background-color: transparent;"
        )
        layout.addWidget(title)

        self._items: dict[str, QLabel] = {}
        for key, label in NAV_ITEMS:
            item = QLabel(label)
            item.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            item.setStyleSheet(_STYLE_INACTIVE)
            layout.addWidget(item)
            self._items[key] = item

        layout.addStretch()

    def set_active(self, key: str) -> None:
        for k, label in self._items.items():
            label.setStyleSheet(_STYLE_ACTIVE if k == key else _STYLE_INACTIVE)
