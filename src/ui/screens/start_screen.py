from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog,
)
from PySide6.QtCore import Qt, Signal

from ui.styles import BTN_PRIMARY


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
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #e8e8e8;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Discover · Apply · Deploy · Monitor")
        subtitle.setStyleSheet("font-size: 13px; color: #9a9a9a;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(24)

        hint = QLabel("Bitte wähle einen Ordner für dein Projekt aus.")
        hint.setStyleSheet("font-size: 13px; color: #b9b9b9;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setWordWrap(True)
        layout.addWidget(hint)

        layout.addSpacing(8)

        self._path_label = QLabel("—")
        self._path_label.setStyleSheet(
            "font-size: 12px; color: #9d9d9d; font-family: monospace;"
            "background-color: #1f1f1f; padding: 8px; border-radius: 4px;"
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
        self._start_btn.setStyleSheet(BTN_PRIMARY)
        self._start_btn.clicked.connect(self._on_start)
        layout.addWidget(self._start_btn)

        layout.addSpacing(8)

        workflow_hint = QLabel(
            "Nach der Pfadauswahl konfigurierst du Profil, Coder und Arbeitsmodus.\n"
            "Danach führt dich die KI durch Projektbrief und Boundaries."
        )
        workflow_hint.setStyleSheet("font-size: 12px; color: #b9b9b9;")
        workflow_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        workflow_hint.setWordWrap(True)
        layout.addWidget(workflow_hint)

        outer.addWidget(card)

    def _choose_folder(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Projektordner wählen", "")
        if path:
            self._selected_path = path
            self._path_label.setText(path)
            self._path_label.setStyleSheet(
                "font-size: 12px; color: #e6e6e6; font-family: monospace;"
                "background-color: #1f1f1f; padding: 8px; border-radius: 4px;"
            )
            self._start_btn.setEnabled(True)

    def _on_start(self) -> None:
        if self._selected_path:
            self.project_started.emit(self._selected_path)
