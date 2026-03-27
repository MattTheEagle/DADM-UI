import re
import shutil
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QStackedWidget, QFrame,
)
from PySide6.QtCore import Qt

from state_machine import StateMachine, WorkflowState, WorkflowEvent
from bridge.cli_runner import CliRunner
from bridge.prompt_builder import build_prompt
from ui.widgets.sidebar import Sidebar, NAV_ITEMS
from ui.screens.start_screen import StartScreen
from ui.screens.projektbrief_screen import ProjektbriefScreen
from ui.screens.boundaries_screen import BoundariesScreen
from ui.screens.milestones_screen import MilestonesScreen
from ui.screens.phase_screen import PhaseScreen
from ui.screens.doku_screen import DokuScreen
from ui.widgets.human_decision_dialog import HumanDecisionDialog

DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: sans-serif;
}
QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 6px 14px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #45475a;
}
QPushButton:pressed {
    background-color: #585b70;
}
QPushButton:disabled {
    background-color: #1e1e2e;
    color: #585b70;
    border-color: #313244;
}
QLabel {
    color: #cdd6f4;
}
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px;
    selection-background-color: #585b70;
}
QScrollBar:vertical {
    background: #1e1e2e;
    width: 8px;
    border: none;
}
QScrollBar::handle:vertical {
    background: #45475a;
    border-radius: 4px;
    min-height: 20px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QFrame[frameShape="4"] {
    color: #313244;
}
QFrame[frameShape="5"] {
    color: #313244;
}
"""

# SETUP → None: all SETUP-state navigation is manual (Start/Projektbrief/Boundaries).
_STATE_TO_SCREEN: dict[WorkflowState, str | None] = {
    WorkflowState.SETUP: None,
    WorkflowState.PLAN_REVIEW: "milestones",
    WorkflowState.DISCOVER: "discover",
    WorkflowState.APPLY: "apply",
    WorkflowState.DEPLOY: "deploy",
    WorkflowState.MONITOR: "monitor",
    WorkflowState.COMPLETED: "monitor",
    WorkflowState.AWAITING_HUMAN: None,
    WorkflowState.CONNECTION_TIMEOUT: None,
}


def _count_milestones(plan_text: str) -> int:
    return max(1, len(re.findall(r'^##\s+M\d+', plan_text, re.MULTILINE)))


def _make_separator(vertical: bool) -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.VLine if vertical else QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Plain)
    return line


def _make_placeholder(key: str) -> QWidget:
    w = QWidget()
    layout = QVBoxLayout(w)
    layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label = QLabel(key.upper())
    label.setStyleSheet("color: #45475a; font-size: 24px; font-weight: bold;")
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(label)
    return w


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DAD-M Framework")
        self.setMinimumSize(1024, 700)

        self._sm = StateMachine(self)
        self._current_screen = "start"
        self._project_path: Path | None = None
        self._projektbrief_data: dict | None = None
        self._boundaries_data: dict | None = None
        self._pre_doku_screen = "start"
        self._current_phase = "DISCOVER"
        self._current_milestone_id = "M1"
        self._milestone_count: int = 1
        self._completed_milestones: int = 0
        self._phase_data: dict[str, str] = {
            p: "" for p in ("DISCOVER", "APPLY", "DEPLOY", "MONITOR")
        }
        self._runner: CliRunner | None = None
        self._rework_counts: dict[str, int] = {}
        self._decision_dialog: "HumanDecisionDialog | None" = None

        self._sidebar = Sidebar()
        self._stack = QStackedWidget()
        self._stack_index: dict[str, int] = {}
        self._state_label = QLabel()

        self._build_screens()
        self._build_central()
        self._connect()

        self._sidebar.set_active("start")
        self._update_state_label(self._sm.state)

    # ------------------------------------------------------------------ build

    def _build_screens(self) -> None:
        self._start_screen = StartScreen()
        self._projektbrief_screen = ProjektbriefScreen()
        self._boundaries_screen = BoundariesScreen()
        self._milestones_screen = MilestonesScreen()
        self._discover_screen = PhaseScreen("DISCOVER")
        self._apply_screen = PhaseScreen("APPLY")
        self._deploy_screen = PhaseScreen("DEPLOY")
        self._monitor_screen = PhaseScreen("MONITOR")
        self._doku_screen = DokuScreen()

        real_screens: dict[str, QWidget] = {
            "start":        self._start_screen,
            "projektbrief": self._projektbrief_screen,
            "boundaries":   self._boundaries_screen,
            "milestones":   self._milestones_screen,
            "discover":     self._discover_screen,
            "apply":        self._apply_screen,
            "deploy":       self._deploy_screen,
            "monitor":      self._monitor_screen,
            "doku":         self._doku_screen,
        }

        for key, _ in NAV_ITEMS:
            widget = real_screens.get(key) or _make_placeholder(key)
            idx = self._stack.addWidget(widget)
            self._stack_index[key] = idx

    def _build_central(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_top_bar())
        root.addWidget(_make_separator(vertical=False))
        root.addWidget(self._build_body(), stretch=1)

    def _build_top_bar(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(48)
        bar.setStyleSheet("background-color: #181825;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 16, 0)
        title = QLabel("DAD-M Framework")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #cdd6f4;")
        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(self._state_label)
        return bar

    def _build_body(self) -> QWidget:
        body = QWidget()
        layout = QHBoxLayout(body)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._sidebar)
        layout.addWidget(_make_separator(vertical=True))
        layout.addWidget(self._stack, stretch=1)
        return body

    # ----------------------------------------------------------------- wiring

    def _connect(self) -> None:
        self._sm.state_changed.connect(self._on_state_changed)

        self._start_screen.project_started.connect(self._on_project_started)

        self._projektbrief_screen.boundaries_step_requested.connect(self._on_projektbrief_saved)
        self._projektbrief_screen.abort_requested.connect(self._on_abort)

        self._boundaries_screen.setup_completed.connect(self._on_boundaries_saved)
        self._boundaries_screen.back_to_projektbrief.connect(self._on_back_to_projektbrief_from_boundaries)
        self._boundaries_screen.abort_requested.connect(self._on_abort)

        self._milestones_screen.plan_approved.connect(self._on_plan_approved)
        self._milestones_screen.plan_revision_requested.connect(
            lambda: self._sm.send(WorkflowEvent.PLAN_REVISION_REQUESTED)
        )
        self._milestones_screen.generate_requested.connect(self._on_plan_generate_requested)
        self._milestones_screen.back_to_projektbrief.connect(self._on_back_to_projektbrief_from_milestones)
        self._milestones_screen.back_to_boundaries.connect(self._on_back_to_boundaries_from_milestones)
        self._milestones_screen.abort_requested.connect(self._on_abort)

        # Non-MONITOR phase screens
        for screen in (self._discover_screen, self._apply_screen, self._deploy_screen):
            screen.output_approved.connect(
                lambda: self._sm.send(WorkflowEvent.PHASE_OUTPUT_APPROVED)
            )
            screen.doku_requested.connect(self._on_doku_requested)
            screen.abort_requested.connect(self._on_abort)
            screen.stop_requested.connect(self._on_stop_requested)

        # MONITOR phase screen
        self._monitor_screen.output_approved.connect(self._on_monitor_output_approved)
        self._monitor_screen.next_milestone_requested.connect(self._on_next_milestone)
        self._monitor_screen.doku_requested.connect(self._on_doku_requested)
        self._monitor_screen.abort_requested.connect(self._on_abort)
        self._monitor_screen.stop_requested.connect(self._on_stop_requested)

        # Doku screen
        self._doku_screen.back_requested.connect(self._on_back_from_doku)

    # ----------------------------------------------------------- state changes

    def _on_state_changed(self, _old: WorkflowState, new: WorkflowState) -> None:
        self._update_state_label(new)
        _PHASE_STATES = {WorkflowState.DISCOVER, WorkflowState.APPLY,
                         WorkflowState.DEPLOY, WorkflowState.MONITOR}
        if new in _PHASE_STATES:
            self._current_phase = new.value
            self._switch_screen(_STATE_TO_SCREEN[new])
            self._start_phase(new.value)
            return
        if new == WorkflowState.AWAITING_HUMAN:
            self._show_human_decision_dialog()
            return
        screen_key = _STATE_TO_SCREEN.get(new)
        if screen_key is not None:
            self._switch_screen(screen_key)

    def _switch_screen(self, key: str) -> None:
        self._current_screen = key
        self._stack.setCurrentIndex(self._stack_index[key])
        self._sidebar.set_active(key)

    def _update_state_label(self, state: WorkflowState) -> None:
        self._state_label.setText(f"State: {state.value}")
        self._state_label.setStyleSheet("color: #a6e3a1; font-size: 12px;")

    # ---------------------------------------------------------- signal handlers

    def _on_project_started(self, path: str) -> None:
        self._project_path = Path(path)
        self._switch_screen("projektbrief")
        if self._projektbrief_data:
            self._projektbrief_screen.populate(self._projektbrief_data)

    def _on_projektbrief_saved(self, data: dict) -> None:
        self._projektbrief_data = data
        self._write_projectbrief(data)
        self._switch_screen("boundaries")
        if self._boundaries_data:
            self._boundaries_screen.populate(self._boundaries_data)

    def _on_boundaries_saved(self, data: dict) -> None:
        self._boundaries_data = data
        self._write_boundaries(data)
        self._sm.send(WorkflowEvent.SETUP_COMPLETED)  # → PLAN_REVIEW → milestones

    def _on_plan_approved(self, plan_text: str) -> None:
        self._write_milestone_plan(plan_text)
        self._milestone_count = _count_milestones(plan_text)
        self._completed_milestones = 0
        self._current_milestone_id = "M1"
        self._sm.set_has_more_milestones(self._milestone_count > 1)
        self._sm.send(WorkflowEvent.PLAN_APPROVED)  # → DISCOVER

    def _on_back_to_projektbrief_from_boundaries(self) -> None:
        self._switch_screen("projektbrief")
        if self._projektbrief_data:
            self._projektbrief_screen.populate(self._projektbrief_data)

    def _on_back_to_projektbrief_from_milestones(self) -> None:
        self._archive_projektbrief_set()
        self._sm.reset_to_setup()
        self._switch_screen("projektbrief")
        if self._projektbrief_data:
            self._projektbrief_screen.populate(self._projektbrief_data)

    def _on_back_to_boundaries_from_milestones(self) -> None:
        self._archive_boundaries_set()
        self._sm.reset_to_setup()
        self._switch_screen("boundaries")
        if self._boundaries_data:
            self._boundaries_screen.populate(self._boundaries_data)

    def _on_doku_requested(self) -> None:
        self._pre_doku_screen = self._current_screen
        for phase, out in self._phase_data.items():
            self._doku_screen.set_phase_data(phase, out)
        self._switch_screen("doku")

    def _on_back_from_doku(self) -> None:
        self._switch_screen(self._pre_doku_screen)

    def _show_human_decision_dialog(self) -> None:
        artifact = self._build_human_decision_artifact()
        self._decision_dialog = HumanDecisionDialog(artifact, self)
        self._decision_dialog.decision_submitted.connect(self._on_human_decision_submitted)
        self._decision_dialog.deferred.connect(self._on_human_decision_deferred)
        self._decision_dialog.exec()
        self._decision_dialog = None

    def _on_human_decision_submitted(self, decision: str, notes: str) -> None:
        self._write_human_decision(decision, notes)
        self._sm.send(WorkflowEvent.HUMAN_DECISION_SUBMITTED)
        if decision in ("reject", "modify"):
            phase = self._current_phase
            self._rework_counts[phase] = self._rework_counts.get(phase, 0) + 1
            if self._rework_counts[phase] <= 2:
                self._start_rework(phase)

    def _on_human_decision_deferred(self, notes: str) -> None:
        self._write_human_decision("defer", notes)

    def _start_rework(self, phase: str) -> None:
        if not self._project_path:
            return
        screen = self._phase_screen_for(phase)
        prompt = build_prompt(
            str(self._project_path), f"{phase}_REWORK",
            self._current_milestone_id,
            rework_attempt=self._rework_counts[phase],
        )
        if self._runner:
            self._runner.deleteLater()
        self._runner = CliRunner(self)
        self._runner.output_line.connect(screen.append_output)
        self._runner.finished.connect(
            lambda code: self._on_runner_finished(code, screen, phase)
        )
        screen.set_running(True)
        self._runner.start(str(self._project_path), prompt)

    def _build_human_decision_artifact(self) -> str:
        return (
            f"artifact: human-decision-record\n"
            f"milestone: {self._current_milestone_id}\n"
            f"phase: {self._current_phase}\n"
            f"trigger: <pending>\n"
            f"date: \n"
            f"decided-by: \n\n"
            f"summary:\n  <beschreibe die Situation>\n\n"
            f"blocking-reasons:\n  - \n\n"
            f"options:\n  - option: \n    risks: \n\n"
            f"recommended-option: \n\n"
            f"evidence-refs:\n  - \n\n"
            f"decision: approve | reject | modify | defer\n"
            f"decision-notes: "
        )

    def _write_human_decision(self, decision: str, notes: str) -> None:
        if not self._project_path:
            return
        dest = (self._project_path / "docs" / "decisions" /
                f"human-decision-{self._current_milestone_id}-{self._current_phase}.md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        content = self._build_human_decision_artifact()
        content = content.replace(
            "decision: approve | reject | modify | defer\ndecision-notes: ",
            f"decision: {decision}\ndecision-notes: {notes}"
        )
        dest.write_text(content, encoding="utf-8")

    def _on_monitor_output_approved(self) -> None:
        has_more = self._sm._has_more_milestones
        self._monitor_screen.show_completion(has_more)
        if not has_more:
            # No next milestone — fire transition to COMPLETED now
            self._sm.send(WorkflowEvent.PHASE_OUTPUT_APPROVED)

    def _on_next_milestone(self) -> None:
        self._completed_milestones += 1
        self._current_milestone_id = f"M{self._completed_milestones + 1}"
        self._sm.set_has_more_milestones(
            self._completed_milestones < self._milestone_count - 1
        )
        for phase in self._phase_data:
            self._phase_data[phase] = ""
        self._rework_counts = {}
        self._monitor_screen.reset()
        self._sm.send(WorkflowEvent.PHASE_OUTPUT_APPROVED)  # → DISCOVER

    def _on_plan_generate_requested(self) -> None:
        if not self._project_path:
            return
        if self._runner and self._runner.is_running:
            return
        prompt = build_prompt(str(self._project_path), "PLAN", "")
        if self._runner:
            self._runner.deleteLater()
        self._runner = CliRunner(self)
        self._runner.output_line.connect(self._milestones_screen.append_plan)
        self._runner.finished.connect(self._on_plan_runner_finished)
        self._milestones_screen.clear_plan()
        self._milestones_screen.set_running(True)
        self._runner.start(str(self._project_path), prompt)

    def _on_plan_runner_finished(self, exit_code: int) -> None:
        self._milestones_screen.set_running(False)
        if exit_code != 0:
            self._milestones_screen.set_error(
                f"Fehler: Claude beendet mit Exit-Code {exit_code}"
            )
            return
        plan_text = self._milestones_screen.get_plan()
        self._milestone_count = _count_milestones(plan_text)
        self._sm.set_has_more_milestones(self._milestone_count > 1)

    def _start_phase(self, phase_name: str) -> None:
        if not self._project_path:
            return
        if self._runner and self._runner.is_running:
            return
        screen = self._phase_screen_for(phase_name)
        prompt = build_prompt(str(self._project_path), phase_name, self._current_milestone_id)
        if self._runner:
            self._runner.deleteLater()
        self._runner = CliRunner(self)
        self._runner.output_line.connect(screen.append_output)
        self._runner.finished.connect(
            lambda code: self._on_runner_finished(code, screen, phase_name)
        )
        screen.set_running(True)
        self._runner.start(str(self._project_path), prompt)

    def _on_stop_requested(self) -> None:
        if self._runner:
            self._runner.stop()

    def _on_runner_finished(self, exit_code: int, screen: "PhaseScreen", phase_name: str) -> None:
        screen.set_running(False)
        if exit_code != 0:
            screen.set_error(exit_code)
            return
        output_text = screen.get_output()
        self._save_phase_output(phase_name, output_text)

    def _save_phase_output(self, phase: str, output_text: str) -> None:
        if not self._project_path or not output_text.strip():
            return
        dest = (self._project_path / "docs" / "decisions" /
                f"{self._current_milestone_id}-{phase.lower()}-output.md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(output_text, encoding="utf-8")
        self._phase_data[phase] = output_text

    def _phase_screen_for(self, phase_name: str):
        return {
            "DISCOVER": self._discover_screen,
            "APPLY":    self._apply_screen,
            "DEPLOY":   self._deploy_screen,
            "MONITOR":  self._monitor_screen,
        }[phase_name]

    def _on_abort(self) -> None:
        if self._runner and self._runner.is_running:
            self._runner.stop()
        self._sm.send(WorkflowEvent.ABORT_WORKFLOW)  # → SETUP
        for screen in (self._discover_screen, self._apply_screen,
                       self._deploy_screen, self._monitor_screen):
            screen.reset()
        self._project_path = None
        self._projektbrief_data = None
        self._boundaries_data = None
        self._switch_screen("start")

    # ----------------------------------------------------------------- file IO

    def _write_projectbrief(self, data: dict) -> None:
        if not self._project_path:
            return
        dest = self._project_path / "context" / "setup" / "projectbrief.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        lines = ["# Project Brief\n"]
        for key, value in data.items():
            lines.append(f"{key}: {value}\n")
        dest.write_text("".join(lines), encoding="utf-8")

    def _write_boundaries(self, data: dict) -> None:
        if not self._project_path:
            return
        dest = self._project_path / "context" / "setup" / "boundaries.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        lines = ["# Boundaries\n"]
        for key, value in data.items():
            lines.append(f"{key}: {value}\n")
        dest.write_text("".join(lines), encoding="utf-8")

    def _write_milestone_plan(self, text: str) -> None:
        if not self._project_path:
            return
        dest = self._project_path / "context" / "setup" / "milestone-plan.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(f"# Milestone Plan\n\n{text}\n", encoding="utf-8")

    def _archive_projektbrief_set(self) -> None:
        """Archive projectbrief.md, boundaries.md, milestone-plan.md if they exist."""
        if not self._project_path:
            return
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        archive_dir = self._project_path / "archive" / f"setup-{ts}"
        files = ["context/setup/projectbrief.md",
                 "context/setup/boundaries.md",
                 "context/setup/milestone-plan.md"]
        self._archive_files(archive_dir, files)

    def _archive_boundaries_set(self) -> None:
        """Archive boundaries.md and milestone-plan.md if they exist."""
        if not self._project_path:
            return
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        archive_dir = self._project_path / "archive" / f"setup-{ts}"
        files = ["context/setup/boundaries.md",
                 "context/setup/milestone-plan.md"]
        self._archive_files(archive_dir, files)

    def _archive_files(self, archive_dir: Path, relative_paths: list[str]) -> None:
        sources = [self._project_path / p for p in relative_paths]
        existing = [s for s in sources if s.exists()]
        if not existing:
            return
        archive_dir.mkdir(parents=True, exist_ok=True)
        for src in existing:
            shutil.copy2(src, archive_dir / src.name)
