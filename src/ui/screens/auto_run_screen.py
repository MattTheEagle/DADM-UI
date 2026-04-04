from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QPlainTextEdit,
)

from ui.styles import BTN_DANGER, BTN_NEUTRAL, BTN_PRIMARY, BTN_SUCCESS, build_header, make_separator


class AutoRunScreen(QWidget):
    stop_requested = Signal()
    doku_requested = Signal()
    abort_requested = Signal()
    output_approved = Signal()
    next_milestone_requested = Signal()
    submit_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        doku_btn = QPushButton("Dokumentation")
        doku_btn.setStyleSheet(BTN_NEUTRAL)
        doku_btn.clicked.connect(self.doku_requested)

        abort_btn = QPushButton("Beende Workflow")
        abort_btn.setStyleSheet(BTN_DANGER)
        abort_btn.clicked.connect(self.abort_requested)

        root.addWidget(build_header("Aktuelle Phase", doku_btn, abort_btn))
        root.addWidget(make_separator())

        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(40, 24, 40, 24)
        bl.setSpacing(12)

        # Status row
        status_row = QHBoxLayout()
        self._milestone_label = QLabel("—")
        self._milestone_label.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #e2e2e2;"
        )
        status_row.addWidget(self._milestone_label)
        status_row.addSpacing(24)
        self._phase_label = QLabel("—")
        self._phase_label.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #d0d0d0;"
        )
        status_row.addWidget(self._phase_label)
        status_row.addStretch()

        self._stop_btn = QPushButton("■ Stopp")
        self._stop_btn.setStyleSheet(BTN_DANGER)
        self._stop_btn.setVisible(False)
        self._stop_btn.clicked.connect(self.stop_requested)
        status_row.addWidget(self._stop_btn)
        bl.addLayout(status_row)

        bl.addWidget(make_separator())

        output_lbl = QLabel("Output")
        output_lbl.setStyleSheet("font-size: 13px; font-weight: bold; color: #b9b9b9;")
        bl.addWidget(output_lbl)

        self._output_view = QPlainTextEdit()
        self._output_view.setReadOnly(True)
        self._output_view.setMinimumHeight(280)
        self._output_view.setPlaceholderText("— Warte auf Output —")
        bl.addWidget(self._output_view, stretch=1)

        input_lbl = QLabel("Eingabe")
        input_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #b9b9b9;")
        bl.addWidget(input_lbl)

        self._input_view = QPlainTextEdit()
        self._input_view.setMinimumHeight(88)
        self._input_view.setPlaceholderText(
            "Antwort auf KI-Frage oder Human-Decision (approve/reject/modify/defer + Notiz)"
        )
        bl.addWidget(self._input_view)

        action_row = QHBoxLayout()
        self._submit_btn = QPushButton("Senden")
        self._submit_btn.setStyleSheet(BTN_NEUTRAL)
        self._submit_btn.clicked.connect(self._on_submit_clicked)
        action_row.addWidget(self._submit_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        action_row.addStretch()

        self._approve_btn = QPushButton("Nächste Phase →")
        self._approve_btn.setStyleSheet(BTN_PRIMARY)
        self._approve_btn.clicked.connect(self.output_approved.emit)
        self._approve_btn.setVisible(False)
        action_row.addWidget(self._approve_btn)

        self._next_btn = QPushButton("Nächsten Milestone starten →")
        self._next_btn.setStyleSheet(BTN_SUCCESS)
        self._next_btn.clicked.connect(self.next_milestone_requested.emit)
        self._next_btn.setVisible(False)
        action_row.addWidget(self._next_btn)
        bl.addLayout(action_row)

        self._error_label = QLabel("")
        self._error_label.setStyleSheet("color: #f38ba8; font-size: 12px;")
        self._error_label.setVisible(False)
        bl.addWidget(self._error_label)

        # Analyse panel — hidden by default, shown in M14
        self._analyze_panel = self._build_analyze_panel()
        self._analyze_panel.setVisible(False)
        bl.addWidget(self._analyze_panel)

        root.addWidget(body, stretch=1)
        self._work_mode = "Review"
        self._awaiting_human = False

    # ------------------------------------------------------------------ build

    def _build_analyze_panel(self) -> QWidget:
        from PySide6.QtWidgets import QGridLayout
        panel = QWidget()
        panel.setStyleSheet(
            "background-color: #1f1f1f; border: 1px solid #3b3b3b; border-radius: 6px;"
        )
        grid = QGridLayout(panel)
        grid.setContentsMargins(16, 10, 16, 10)
        grid.setHorizontalSpacing(32)
        grid.setVerticalSpacing(6)

        def _metric(label: str) -> QLabel:
            col = QWidget()
            cl = QVBoxLayout(col)
            cl.setContentsMargins(0, 0, 0, 0)
            cl.setSpacing(2)
            lbl = QLabel(label)
            lbl.setStyleSheet("font-size: 11px; color: #b0b0b0;")
            val = QLabel("—")
            val.setStyleSheet("font-size: 14px; font-weight: bold; color: #e6e6e6;")
            cl.addWidget(lbl)
            cl.addWidget(val)
            return col, val

        # Row 0: basic metrics
        col, self._total_time_val = _metric("Gesamtlaufzeit")
        grid.addWidget(col, 0, 0)
        col, self._phase_time_val = _metric("Phase-Laufzeit")
        grid.addWidget(col, 0, 1)
        col, self._milestone_time_val = _metric("Milestone-Laufzeit")
        grid.addWidget(col, 0, 2)
        col, self._tokens_val = _metric("Tokens (letzter Stand)")
        grid.addWidget(col, 0, 3)
        col, self._hd_count_val = _metric("Human Decisions")
        grid.addWidget(col, 0, 4)
        col, self._rework_count_val = _metric("Reworks")
        grid.addWidget(col, 0, 5)

        # Row 1: average durations
        col, self._avg_phase_val = _metric("Ø Phase")
        grid.addWidget(col, 1, 0)
        col, self._avg_discover_val = _metric("Ø Discover")
        grid.addWidget(col, 1, 1)
        col, self._avg_apply_val = _metric("Ø Apply")
        grid.addWidget(col, 1, 2)
        col, self._avg_deploy_val = _metric("Ø Deploy")
        grid.addWidget(col, 1, 3)
        col, self._avg_monitor_val = _metric("Ø Monitor")
        grid.addWidget(col, 1, 4)
        col, self._avg_milestone_val = _metric("Ø Milestone")
        grid.addWidget(col, 1, 5)

        grid.setColumnStretch(6, 1)

        return panel

    # ----------------------------------------------------------------- public

    def set_milestone(self, milestone_id: str, total: int) -> None:
        num = int(milestone_id.lstrip("M")) if milestone_id.startswith("M") else "?"
        self._milestone_label.setText(f"Milestone {num} / {total}")

    def set_phase(self, phase_name: str) -> None:
        self._phase_label.setText(phase_name)

    def append_output(self, line: str) -> None:
        self._output_view.appendPlainText(line)

    def set_output(self, text: str) -> None:
        self._output_view.setPlainText(text)

    def get_output(self) -> str:
        return self._output_view.toPlainText()

    def clear_output(self) -> None:
        self._output_view.setPlainText("")

    def clear_input(self) -> None:
        self._input_view.setPlainText("")

    def set_work_mode(self, mode: str) -> None:
        normalized = "Analyse" if mode == "Analyze" else mode
        self._work_mode = normalized
        self.show_analyze_panel(normalized == "Analyse")

    def configure_phase_controls(self, phase_name: str, has_more_milestones: bool, work_mode: str = "") -> None:
        review = (work_mode or self._work_mode) == "Review"
        self._awaiting_human = False
        self._submit_btn.setEnabled(False)
        self._input_view.setPlaceholderText(
            "Antwort auf KI-Frage oder Human-Decision (approve/reject/modify/defer + Notiz)"
            if not review and self._awaiting_human else
            "Eingabe nur bei Human-Decision aktiv"
        )
        if not review:
            self._approve_btn.setVisible(False)
            self._next_btn.setVisible(False)
            return
        if phase_name == "MONITOR":
            self._approve_btn.setText("Workflow abschließen →")
            self._approve_btn.setVisible(True)
            self._next_btn.setVisible(has_more_milestones)
        else:
            self._approve_btn.setText("Output bestätigen →")
            self._approve_btn.setVisible(True)
            self._next_btn.setVisible(False)

    def set_awaiting_human(self, active: bool) -> None:
        """Enable/disable submit for human decision input across all modes."""
        self._awaiting_human = active
        self._submit_btn.setEnabled(active)
        self._input_view.setPlaceholderText(
            "Entscheidung eingeben: approve / reject / modify / defer (+ Notiz)"
            if active else
            "Eingabe nur bei Human-Decision aktiv"
        )

    def set_running(self, running: bool) -> None:
        self._stop_btn.setVisible(running)
        self._submit_btn.setEnabled((not running) and self._awaiting_human)
        self._input_view.setReadOnly(running)
        if self._work_mode == "Review":
            self._approve_btn.setEnabled(not running)
            self._next_btn.setEnabled(not running)
        if not running:
            self._error_label.setVisible(False)

    def set_error(self, exit_code: int) -> None:
        self._error_label.setText(f"Fehler: AI beendet mit Exit-Code {exit_code}")
        self._error_label.setVisible(True)

    def show_analyze_panel(self, visible: bool) -> None:
        self._analyze_panel.setVisible(visible)

    def update_analyze(self, total_time: str, phase_time: str, milestone_time: str,
                       tokens: str, hd_count: str, rework_count: str = "0",
                       avg_phase: str = "—", avg_discover: str = "—",
                       avg_apply: str = "—", avg_deploy: str = "—",
                       avg_monitor: str = "—", avg_milestone: str = "—") -> None:
        self._total_time_val.setText(total_time)
        self._phase_time_val.setText(phase_time)
        self._milestone_time_val.setText(milestone_time)
        self._tokens_val.setText(tokens)
        self._hd_count_val.setText(hd_count)
        self._rework_count_val.setText(rework_count)
        self._avg_phase_val.setText(avg_phase)
        self._avg_discover_val.setText(avg_discover)
        self._avg_apply_val.setText(avg_apply)
        self._avg_deploy_val.setText(avg_deploy)
        self._avg_monitor_val.setText(avg_monitor)
        self._avg_milestone_val.setText(avg_milestone)

    # ---------------------------------------------------------------- private

    def _on_submit_clicked(self) -> None:
        text = self._input_view.toPlainText().strip()
        if not text:
            return
        self.submit_requested.emit(text)
