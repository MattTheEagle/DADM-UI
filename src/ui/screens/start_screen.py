from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog,
)
from PySide6.QtCore import Qt, Signal


class StartScreen(QWidget):
    project_started = Signal(str)  # selected project folder path

    def __init__(self, parent=None):
        super().__init__(parent)
        self._selected_path: str | None = None

        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QWidget()
        card.setFixedWidth(480)
        layout = QVBoxLayout(card)
        layout.setSpacing(16)

        title = QLabel("DAD-M Framework")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #89b4fa;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Discover · Apply · Deploy · Monitor")
        subtitle.setStyleSheet("font-size: 13px; color: #6c7086;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(24)

        hint = QLabel("Bitte wähle einen Ordner für dein Projekt aus.")
        hint.setStyleSheet("font-size: 13px; color: #a6adc8;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setWordWrap(True)
        layout.addWidget(hint)

        layout.addSpacing(8)

        self._path_label = QLabel("—")
        self._path_label.setStyleSheet(
            "font-size: 12px; color: #585b70; font-family: monospace;"
            "background-color: #181825; padding: 8px; border-radius: 4px;"
        )
        self._path_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._path_label.setWordWrap(True)
        layout.addWidget(self._path_label)

        layout.addSpacing(8)

        choose_btn = QPushButton("Ordner wählen")
        choose_btn.clicked.connect(self._choose_folder)
        layout.addWidget(choose_btn)

        layout.addSpacing(4)

        self._start_btn = QPushButton("Starte Projekt")
        self._start_btn.setEnabled(False)
        self._start_btn.setStyleSheet(
            "QPushButton { background-color: #89b4fa; color: #1e1e2e; font-weight: bold;"
            "border: none; border-radius: 4px; padding: 8px 14px; }"
            "QPushButton:hover { background-color: #b4befe; }"
            "QPushButton:disabled { background-color: #1e1e2e; color: #585b70;"
            "border: 1px solid #313244; }"
        )
        self._start_btn.clicked.connect(self._on_start)
        layout.addWidget(self._start_btn)

        outer.addWidget(card)

    def _choose_folder(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Projektordner wählen", "")
        if path:
            self._selected_path = path
            self._path_label.setText(path)
            self._path_label.setStyleSheet(
                "font-size: 12px; color: #cdd6f4; font-family: monospace;"
                "background-color: #181825; padding: 8px; border-radius: 4px;"
            )
            self._start_btn.setEnabled(True)

    def _on_start(self) -> None:
        if self._selected_path:
            self.project_started.emit(self._selected_path)
