import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow, DARK_STYLE


def main() -> None:
    app = QApplication(sys.argv)
    app.setDesktopFileName("dadm-ui")
    app.setOrganizationName("DADM")
    app.setApplicationName("DAD-M Framework")
    app.setStyleSheet(DARK_STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
