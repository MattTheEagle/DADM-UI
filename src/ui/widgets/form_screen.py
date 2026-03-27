"""Shared base for form-based setup screens (ProjektbriefScreen, BoundariesScreen)."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QScrollArea, QFrame,
)
from PySide6.QtCore import Qt


class FormScreen(QWidget):
    """
    Base class for scrollable form screens.

    Subclasses provide _FIELDS = [(key, label, multiline), ...] and call
    _build_form(layout) to populate the scroll area body.
    """

    _FIELDS: list[tuple[str, str, bool]] = []

    def __init__(self, parent=None):
        super().__init__(parent)
        self._widgets: dict[str, QLineEdit | QPlainTextEdit] = {}

    def _build_scroll_body(self) -> tuple[QScrollArea, QVBoxLayout]:
        """Return (scroll_area, form_layout) ready for subclass content."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        form_widget = QWidget()
        form = QVBoxLayout(form_widget)
        form.setContentsMargins(40, 24, 40, 24)
        form.setSpacing(16)

        scroll.setWidget(form_widget)
        return scroll, form

    def _add_fields(self, form: QVBoxLayout) -> None:
        """Append all _FIELDS widgets into form and store in self._widgets."""
        for key, label, multiline in self._FIELDS:
            lbl = QLabel(label)
            lbl.setStyleSheet("font-size: 13px; color: #a6adc8;")
            form.addWidget(lbl)
            if multiline:
                widget: QLineEdit | QPlainTextEdit = QPlainTextEdit()
                widget.setFixedHeight(80)
                widget.textChanged.connect(self._update_next_btn)
            else:
                widget = QLineEdit()
                widget.textChanged.connect(self._update_next_btn)
            self._widgets[key] = widget
            form.addWidget(widget)

    # ----------------------------------------------------------------- public

    def populate(self, data: dict) -> None:
        for key, widget in self._widgets.items():
            value = data.get(key, "")
            if isinstance(widget, QPlainTextEdit):
                widget.setPlainText(value)
            else:
                widget.setText(value)

    def get_data(self) -> dict:
        result = {}
        for key, widget in self._widgets.items():
            if isinstance(widget, QPlainTextEdit):
                result[key] = widget.toPlainText().strip()
            else:
                result[key] = widget.text().strip()
        return result

    # ----------------------------------------------------------------- private

    def _update_next_btn(self) -> None:
        all_filled = all(
            (w.toPlainText().strip() if isinstance(w, QPlainTextEdit) else w.text().strip())
            for w in self._widgets.values()
        )
        self._next_btn.setEnabled(all_filled)
