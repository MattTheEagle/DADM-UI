from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QRadioButton, QButtonGroup, QFrame,
)

from ui.styles import BTN_PRIMARY, BTN_DANGER, build_header

_PROFILE_LABEL_TO_KEY = {
    "Standard":   "standard",
    "Fast":       "fast",
    "Strict":     "strict",
    "Entwickler": "development",
}

_PROFILES    = list(_PROFILE_LABEL_TO_KEY.keys())
_CODERS      = ["Claude", "Codex"]
_WORK_MODES  = ["Review", "Auto Run", "Analyse"]

_DEFAULTS = {"profile": "Standard", "coder": "Claude", "work_mode": "Review", "input_mode": "Fortgeschritten"}


def _radio_group(parent: QWidget, options: list[str], default: str) -> tuple[QWidget, QButtonGroup]:
    container = QWidget(parent)
    layout = QHBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(16)
    group = QButtonGroup(parent)
    for i, opt in enumerate(options):
        btn = QRadioButton(opt)
        btn.setChecked(opt == default)
        group.addButton(btn, i)
        layout.addWidget(btn)
    layout.addStretch()
    return container, group


def _section(title: str) -> QLabel:
    lbl = QLabel(title)
    lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #b9b9b9;")
    return lbl


def _h_line() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setFrameShadow(QFrame.Shadow.Plain)
    f.setStyleSheet("color: #3a3a3a; margin: 4px 0;")
    return f


class ModusScreen(QWidget):
    modus_confirmed = Signal(dict)   # {profile, coder, work_mode, input_mode}
    abort_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)
        root.addWidget(build_header("Modus", abort_btn))

        outer = QVBoxLayout()
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QWidget()
        card.setFixedWidth(560)
        card.setStyleSheet(
            "background-color: #1f1f1f; border: 1px solid #3b3b3b; border-radius: 8px;"
        )
        cl = QVBoxLayout(card)
        cl.setContentsMargins(32, 28, 32, 28)
        cl.setSpacing(14)

        # Profil
        cl.addWidget(_section("Profil"))
        profile_widget, self._profile_group = _radio_group(card, _PROFILES, _DEFAULTS["profile"])
        cl.addWidget(profile_widget)

        cl.addWidget(_h_line())

        # Coder
        cl.addWidget(_section("Coder"))
        coder_widget, self._coder_group = _radio_group(card, _CODERS, _DEFAULTS["coder"])
        cl.addWidget(coder_widget)

        cl.addWidget(_h_line())

        # Arbeitsmodus
        cl.addWidget(_section("Arbeitsmodus"))
        mode_widget, self._mode_group = _radio_group(card, _WORK_MODES, _DEFAULTS["work_mode"])
        cl.addWidget(mode_widget)

        cl.addSpacing(8)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self._confirm_btn = QPushButton("Starte Setup →")
        self._confirm_btn.setStyleSheet(BTN_PRIMARY)
        self._confirm_btn.clicked.connect(self._on_confirm)
        btn_row.addWidget(self._confirm_btn)
        cl.addLayout(btn_row)
        self._confirm_default_text = self._confirm_btn.text()

        outer.addWidget(card)
        wrapper = QWidget()
        wrapper.setLayout(outer)
        root.addWidget(wrapper, stretch=1)

    # ----------------------------------------------------------------- public

    def get_config(self) -> dict:
        profile_label = self._profile_group.checkedButton().text()
        return {
            "profile":    _PROFILE_LABEL_TO_KEY[profile_label],
            "coder":      self._coder_group.checkedButton().text(),
            "work_mode":  self._mode_group.checkedButton().text(),
            "input_mode": "Fortgeschritten",
        }

    def set_confirm_loading(self, loading: bool) -> None:
        if loading:
            self._confirm_btn.setText("Lade Setup")
            self._confirm_btn.setEnabled(False)
            return
        self._confirm_btn.setText(self._confirm_default_text)
        self._confirm_btn.setEnabled(True)

    # ----------------------------------------------------------------- private

    def _on_confirm(self) -> None:
        self.modus_confirmed.emit(self.get_config())
