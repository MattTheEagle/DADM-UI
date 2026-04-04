import re
import shutil
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import QTimer, QElapsedTimer
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QStackedWidget, QMessageBox,
)

from state_machine import StateMachine, WorkflowState, WorkflowEvent
from bridge.cli_runner import CliRunner
from bridge.codex_runner import CodexRunner
from bridge.prompt_builder import build_prompt
from ui.styles import make_separator
from ui.screens.start_screen import StartScreen
from ui.screens.setup_screen import SetupScreen
from ui.screens.milestones_screen import MilestonesScreen
from ui.screens.doku_screen import DokuScreen
from ui.screens.modus_screen import ModusScreen
from ui.screens.auto_run_screen import AutoRunScreen

DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #151515;
    color: #e6e6e6;
    font-family: sans-serif;
}
QPushButton {
    background-color: #2b2b2b;
    color: #e6e6e6;
    border: 1px solid #434343;
    border-radius: 4px;
    padding: 6px 14px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #3a3a3a;
}
QPushButton:pressed {
    background-color: #4a4a4a;
}
QPushButton:disabled {
    background-color: #1b1b1b;
    color: #8a8a8a;
    border-color: #2b2b2b;
}
QLabel {
    color: #e6e6e6;
}
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #232323;
    color: #f0f0f0;
    border: 1px solid #434343;
    border-radius: 4px;
    padding: 4px;
    selection-background-color: #555555;
}
QScrollBar:vertical {
    background: #151515;
    width: 8px;
    border: none;
}
QScrollBar::handle:vertical {
    background: #444444;
    border-radius: 4px;
    min-height: 20px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QFrame[frameShape="4"] {
    color: #2f2f2f;
}
QFrame[frameShape="5"] {
    color: #2f2f2f;
}
"""

# SETUP → None: all SETUP-state navigation is manual (Start/Projektbrief/Boundaries).
_STATE_TO_SCREEN: dict[WorkflowState, str | None] = {
    WorkflowState.SETUP: None,
    WorkflowState.PLAN_REVIEW: "milestones",
    WorkflowState.DISCOVER: "auto-run",
    WorkflowState.APPLY: "auto-run",
    WorkflowState.DEPLOY: "auto-run",
    WorkflowState.MONITOR: "auto-run",
    WorkflowState.COMPLETED: "auto-run",
    WorkflowState.AWAITING_HUMAN: "auto-run",
}


def _count_milestones(plan_text: str) -> int:
    return max(1, len(re.findall(r'^##\s+M\d+', plan_text, re.MULTILINE)))


def _normalize_work_mode(mode: str) -> str:
    if mode == "Analyze":
        return "Analyse"
    return mode



class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DAD-M Framework")
        self.setMinimumSize(1920, 1080)

        self._sm = StateMachine(self)
        self._current_screen = "start"
        self._project_path: Path | None = None
        self._current_phase = "DISCOVER"
        self._current_milestone_id = "M1"
        self._milestone_count: int = 1
        self._completed_milestones: int = 0
        self._phase_data: dict[str, str] = {
            p: "" for p in ("DISCOVER", "APPLY", "DEPLOY", "MONITOR")
        }
        self._runner: CliRunner | None = None
        self._active_phase_run_id: str | None = None
        self._live_phase_output_text: str = ""
        self._rework_counts: dict[str, int] = {}
        self._session_config: dict = {
            "profile": "standard",
            "coder": "Claude",
            "work_mode": "Review",
            "input_mode": "Fortgeschritten",
        }
        self._setup_bootstrap_active: bool = False
        self._setup_bootstrap_lines: list[str] = []

        self._total_timer = QElapsedTimer()
        self._phase_timer = QElapsedTimer()
        self._milestone_timer = QElapsedTimer()
        self._active_milestone_timer_id: str | None = None
        self._finalized_milestone_ids: set[str] = set()
        self._metrics: dict = {
            "tokens_latest": 0, "hd_count": 0, "rework_count": 0,
            "discover_times": [], "apply_times": [], "deploy_times": [], "monitor_times": [],
            "milestone_times": [],
        }
        self._live_timer = QTimer(self)
        self._live_timer.setInterval(1000)
        self._live_timer.timeout.connect(self._update_analyze_display)

        self._stack = QStackedWidget()
        self._stack_index: dict[str, int] = {}
        self._state_label = QLabel()

        self._build_screens()
        self._build_central()
        self._connect()

        self._update_state_label(self._sm.state)

    # ------------------------------------------------------------------ build

    def _build_screens(self) -> None:
        self._start_screen = StartScreen()
        self._modus_screen = ModusScreen()
        self._setup_screen = SetupScreen()
        self._milestones_screen = MilestonesScreen()
        self._doku_screen = DokuScreen()
        self._auto_run_screen = AutoRunScreen()

        real_screens: dict[str, QWidget] = {
            "start":    self._start_screen,
            "modus":    self._modus_screen,
            "setup":    self._setup_screen,
            "milestones": self._milestones_screen,
            "doku":     self._doku_screen,
            "auto-run": self._auto_run_screen,
        }

        for key in real_screens:
            idx = self._stack.addWidget(real_screens[key])
            self._stack_index[key] = idx

    def _build_central(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_top_bar())
        root.addWidget(make_separator(vertical=False))
        root.addWidget(self._build_body(), stretch=1)

    def _build_top_bar(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(48)
        bar.setStyleSheet("background-color: #1d1d1d;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 16, 0)
        title = QLabel("DAD-M Framework")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #f0f0f0;")
        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(self._state_label)
        return bar

    def _build_body(self) -> QWidget:
        body = QWidget()
        layout = QHBoxLayout(body)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._stack, stretch=1)
        return body

    # ----------------------------------------------------------------- wiring

    def _connect(self) -> None:
        self._sm.state_changed.connect(self._on_state_changed)

        self._start_screen.project_started.connect(self._on_project_started)

        self._modus_screen.modus_confirmed.connect(self._on_modus_confirmed)
        self._modus_screen.abort_requested.connect(self._on_abort)

        self._setup_screen.send_requested.connect(self._on_setup_send)
        self._setup_screen.setup_confirmed.connect(self._on_setup_confirmed)
        self._setup_screen.abort_requested.connect(self._on_abort)

        self._milestones_screen.plan_approved.connect(self._on_plan_approved)
        self._milestones_screen.generate_requested.connect(self._on_plan_generate_requested)
        self._milestones_screen.back_to_setup.connect(self._on_back_to_setup_from_milestones)
        self._milestones_screen.abort_requested.connect(self._on_abort)

        # Doku screen
        self._doku_screen.back_requested.connect(self._on_back_from_doku)
        self._doku_screen.abort_requested.connect(self._on_abort)

        # Auto run screen
        self._auto_run_screen.stop_requested.connect(self._on_stop_requested)
        self._auto_run_screen.doku_requested.connect(self._on_doku_requested)
        self._auto_run_screen.abort_requested.connect(self._on_abort)
        self._auto_run_screen.output_approved.connect(self._on_working_output_approved)
        self._auto_run_screen.next_milestone_requested.connect(self._on_next_milestone)
        self._auto_run_screen.submit_requested.connect(self._on_working_submit)

    # ----------------------------------------------------------- state changes

    def _is_auto_run(self) -> bool:
        return self._session_config.get("work_mode") in ("Auto Run", "Analyse")

    def _on_state_changed(self, old: WorkflowState, new: WorkflowState) -> None:
        self._update_state_label(new)
        _PHASE_STATES = {WorkflowState.DISCOVER, WorkflowState.APPLY,
                         WorkflowState.DEPLOY, WorkflowState.MONITOR}
        if new in _PHASE_STATES:
            self._current_phase = new.value
            phase_changed_payload = {
                "name": "PHASE_CHANGED",
                "from_state": old.value,
                "to_state": new.value,
                "phase": new.value,
                "milestone_id": self._current_milestone_id,
            }
            self._sm.send(WorkflowEvent.PHASE_CHANGED, phase_changed_payload)
            self._auto_run_screen.set_work_mode(self._session_config.get("work_mode", "Review"))
            self._auto_run_screen.set_milestone(
                self._current_milestone_id, self._milestone_count
            )
            self._auto_run_screen.set_phase(new.value)
            self._auto_run_screen.configure_phase_controls(
                new.value, self._sm.has_more_milestones,
                self._session_config.get("work_mode", "Review")
            )
            self._switch_screen("auto-run")
            if new == WorkflowState.MONITOR and self._session_config.get("work_mode") == "Analyse":
                tokens = self._metrics.get("tokens_latest", 0)
                token_text = str(tokens) if tokens > 0 else "n/a"
                self._auto_run_screen.append_output(
                    f"[Analyse] Tokens (letzter Stand): {token_text}"
                )
            if self._session_config.get("work_mode") == "Analyse":
                self._phase_timer.start()
                if new == WorkflowState.DISCOVER and old != WorkflowState.AWAITING_HUMAN:
                    self._active_milestone_timer_id = self._current_milestone_id
                    self._milestone_timer.start()
            if old == WorkflowState.AWAITING_HUMAN:
                self._auto_run_screen.set_awaiting_human(False)
            else:
                self._start_phase(new.value, trigger=phase_changed_payload)
            return
        if new == WorkflowState.AWAITING_HUMAN:
            if self._session_config.get("work_mode") == "Analyse":
                self._metrics["hd_count"] = self._metrics.get("hd_count", 0) + 1
            self._auto_run_screen.set_awaiting_human(True)
            self._auto_run_screen.append_output(
                "\n--- HUMAN DECISION REQUIRED ---\n" +
                self._build_human_decision_artifact() +
                "\n--- Entscheide mit: approve / reject / modify / defer (+ Notiz) ---"
            )
            return
        if new == WorkflowState.COMPLETED:
            if self._is_auto_run() and self._project_path:
                self._write_analyse_report()
            self._remove_framework()
        screen_key = _STATE_TO_SCREEN.get(new)
        if screen_key is not None:
            self._switch_screen(screen_key)

    def _switch_screen(self, key: str) -> None:
        self._current_screen = key
        self._stack.setCurrentIndex(self._stack_index[key])

    def _update_state_label(self, state: WorkflowState) -> None:
        self._state_label.setText(f"Status: {state.value}")
        self._state_label.setStyleSheet("color: #bcbcbc; font-size: 12px;")

    # ---------------------------------------------------------- signal handlers

    def _on_project_started(self, path: str) -> None:
        self._project_path = Path(path)
        self._switch_screen("modus")

    def _on_modus_confirmed(self, config: dict) -> None:
        self._modus_screen.set_confirm_loading(True)
        config["work_mode"] = _normalize_work_mode(config.get("work_mode", "Review"))
        self._session_config = config
        self._sm.set_work_mode(config.get("work_mode", "Review"))
        ok, error = self._copy_runtime_assets()
        if not ok:
            self._modus_screen.set_confirm_loading(False)
            QMessageBox.critical(self, "Starte Setup fehlgeschlagen", error)
            return
        self._setup_screen.init_for_mode(config.get("input_mode", "Fortgeschritten"))
        if not self._start_setup_bootstrap_prompt():
            self._modus_screen.set_confirm_loading(False)
            QMessageBox.warning(
                self,
                "Setup-Initialisierung fehlgeschlagen",
                "Automatischer Setup-Prompt konnte nicht gestartet werden.",
            )
            return

    def _start_setup_bootstrap_prompt(self) -> bool:
        if not self._project_path:
            return False
        if self._runner and self._runner.is_running:
            return False
        prompt = build_prompt(
            str(self._project_path), "SETUP", "",
            profile=self._session_config.get("profile", "standard"),
            user_input="",
            input_mode=self._session_config.get("input_mode", "Fortgeschritten"),
            coder=self._session_config.get("coder", "Claude"),
            trigger={
                "name": "SETUP_BOOTSTRAP_STARTED",
                "source": "modus",
                "phase": self._sm.state.value,
                "milestone_id": self._current_milestone_id,
            },
        )
        if self._runner:
            self._runner.deleteLater()
        self._runner = self._make_runner()
        self._setup_bootstrap_active = True
        self._setup_bootstrap_lines = []
        self._runner.output_line.connect(self._on_setup_bootstrap_line)
        self._runner.finished.connect(self._on_setup_bootstrap_finished)
        self._setup_screen.set_running(True)
        self._runner.start(str(self._project_path), prompt, continue_conversation=False)
        return True

    def _on_setup_bootstrap_line(self, line: str) -> None:
        self._setup_bootstrap_lines.append(line)

    @staticmethod
    def _extract_last_message_block(lines: list[str]) -> str:
        text = "\n".join(lines).strip()
        if not text:
            return ""
        blocks = [b.strip() for b in re.split(r"\n\s*\n+", text) if b.strip()]
        return blocks[-1] if blocks else ""

    def _on_setup_bootstrap_finished(self, exit_code: int) -> None:
        self._setup_bootstrap_active = False
        self._setup_screen.set_running(False)
        self._modus_screen.set_confirm_loading(False)
        if exit_code != 0:
            detail = ""
            if self._setup_bootstrap_lines:
                detail = "\n\nDetails:\n" + self._setup_bootstrap_lines[-1]
            QMessageBox.warning(
                self,
                "Setup-Initialisierung fehlgeschlagen",
                f"Automatischer Setup-Prompt konnte nicht gestartet werden (Exit-Code {exit_code})."
                f"{detail}",
            )
            self._switch_screen("modus")
            return
        if self._setup_bootstrap_lines:
            self._setup_screen.set_output(
                self._extract_last_message_block(self._setup_bootstrap_lines)
            )
        self._setup_screen.mark_sent()
        self._switch_screen("setup")

    def _on_setup_send(self, text: str) -> None:
        if not self._project_path:
            return
        if self._runner and self._runner.is_running:
            return
        setup_send_payload = {
            "source": "setup",
            "message": text,
            "phase": self._sm.state.value,
            "milestone_id": self._current_milestone_id,
        }
        if not self._sm.send(WorkflowEvent.USER_MESSAGE_SUBMITTED, setup_send_payload):
            self._setup_screen.append_output("[Workflow] SENDEN-Event wurde verworfen (ungueltige Nutzdaten).")
            return
        # Show only the latest KI run in the setup output window.
        self._setup_screen.clear_output()
        is_first = self._setup_screen.is_first_send()
        if is_first:
            prompt = build_prompt(
                str(self._project_path), "SETUP", "",
                profile=self._session_config.get("profile", "standard"),
                user_input=text,
                input_mode=self._session_config.get("input_mode", "Fortgeschritten"),
                coder=self._session_config.get("coder", "Claude"),
                trigger={
                    "name": "USER_MESSAGE_SUBMITTED",
                    "source": "setup",
                    "phase": self._sm.state.value,
                    "milestone_id": self._current_milestone_id,
                },
            )
            self._setup_screen.mark_sent()
        else:
            prompt = text
        if is_first:
            if self._runner:
                self._runner.deleteLater()
            self._runner = self._make_runner()
        else:
            # Continue the same conversation — reconnect signals
            if self._runner:
                self._runner.output_line.disconnect()
                self._runner.finished.disconnect()
            else:
                self._runner = self._make_runner()
        self._runner.output_line.connect(self._setup_screen.append_output)
        self._runner.finished.connect(self._on_setup_runner_finished)
        self._setup_screen.set_running(True)
        self._runner.start(str(self._project_path), prompt, continue_conversation=not is_first)

    def _on_setup_runner_finished(self, exit_code: int) -> None:
        self._setup_screen.set_running(False)
        if exit_code != 0:
            self._setup_screen.set_confirm_enabled(False)
            self._setup_screen.append_output(
                f"[Fehler] Setup-Lauf fehlgeschlagen (Exit-Code {exit_code}). "
                "Bitte Eingabe oder CLI-Konfiguration pruefen und erneut senden."
            )
            return
        self._setup_screen.enable_confirm()

    @staticmethod
    def _split_setup_output(output: str) -> tuple[str, str]:
        """Split KI output into (projectbrief, boundaries) by section headers."""
        import re
        pb_match = re.search(r'##\s*Projektbrief\s*\n(.*?)(?=##\s*Boundaries|$)', output, re.DOTALL | re.IGNORECASE)
        bd_match = re.search(r'##\s*Boundaries\s*\n(.*?)(?=##\s|\Z)', output, re.DOTALL | re.IGNORECASE)
        projectbrief = pb_match.group(1).strip() if pb_match else output.strip()
        boundaries = bd_match.group(1).strip() if bd_match else ""
        return projectbrief, boundaries

    def _on_setup_confirmed(self, output: str) -> None:
        if not self._project_path:
            return
        # Save KI output split into canonical files
        setup_dir = self._project_path / "context" / "setup"
        setup_dir.mkdir(parents=True, exist_ok=True)
        projectbrief, boundaries = self._split_setup_output(output)
        if projectbrief:
            (setup_dir / "projectbrief.md").write_text(
                f"# Projektbrief\n\n{projectbrief}\n", encoding="utf-8"
            )
        if boundaries:
            (setup_dir / "boundaries.md").write_text(
                f"# Boundaries\n\n{boundaries}\n", encoding="utf-8"
            )
        # Stream milestone plan generation into MilestonesScreen
        self._switch_screen("milestones")
        self._milestones_screen.clear_plan()
        self._milestones_screen.set_running(True)
        prompt = (
            "Erstelle jetzt einen vollständigen Milestone-Plan auf Basis des Projektbriefs.\n\n"
            "Regeln für den Milestone-Plan:\n"
            "- Jeder Milestone enthält: goal, scope, constraints, deliverables, "
            "acceptance criteria, risks and assumptions, dependencies, priority\n"
            "- Milestone-IDs folgen dem Schema M1, M2, M3 ...\n"
            "- Kein Implementierungscode — nur Planung\n"
            "- Gib den Plan als Markdown aus. "
            "Jeder Milestone beginnt mit einer Überschrift ## M{n} — <Titel>."
        )
        had_runner = self._runner is not None
        if self._runner:
            self._runner.output_line.disconnect()
            self._runner.finished.disconnect()
        else:
            self._runner = self._make_runner()
        self._runner.output_line.connect(self._milestones_screen.append_plan)
        self._runner.finished.connect(self._on_plan_runner_finished)
        self._sm.send(WorkflowEvent.SETUP_COMPLETED)  # → PLAN_REVIEW
        self._runner.start(str(self._project_path), prompt, continue_conversation=had_runner)

    def _on_plan_approved(self, plan_text: str) -> None:
        self._write_milestone_plan(plan_text)
        self._milestone_count = _count_milestones(plan_text)
        self._completed_milestones = 0
        self._current_milestone_id = "M1"
        self._sm.send(
            WorkflowEvent.MILESTONE_PLAN_SAVED,
            {
                "path": str(self._project_path / "context" / "setup" / "milestone-plan.md"),
                "milestone_count": self._milestone_count,
            },
        )
        self._sm.set_has_more_milestones(self._milestone_count > 1)
        self._auto_run_screen.set_work_mode(self._session_config.get("work_mode", "Review"))
        if self._session_config.get("work_mode") == "Analyse":
            self._metrics = {
                "tokens_latest": 0, "hd_count": 0, "rework_count": 0,
                "discover_times": [], "apply_times": [], "deploy_times": [], "monitor_times": [],
                "milestone_times": [],
            }
            self._active_milestone_timer_id = None
            self._finalized_milestone_ids = set()
            self._total_timer.start()
            self._live_timer.start()
        else:
            self._live_timer.stop()
        self._sm.send(WorkflowEvent.PLAN_APPROVED)  # → DISCOVER

    def _on_back_to_setup_from_milestones(self) -> None:
        self._archive_setup_set()
        self._sm.reset_to_setup()
        self._setup_screen.init_for_mode(self._session_config.get("input_mode", "Fortgeschritten"))
        self._switch_screen("setup")

    def _on_doku_requested(self) -> None:
        for phase, out in self._phase_data.items():
            if phase == self._current_phase and self._live_phase_output_text.strip():
                out = self._live_phase_output_text
            if not out and self._project_path:
                f = (self._project_path / "docs" / "decisions" /
                     f"{self._current_milestone_id}-{phase.lower()}-output.md")
                if f.exists():
                    out = f.read_text(encoding="utf-8")
                    self._phase_data[phase] = out
            self._doku_screen.set_phase_data(phase, out)
        self._switch_screen("doku")

    def _on_back_from_doku(self) -> None:
        target = _STATE_TO_SCREEN.get(self._sm.state)
        if target is None:
            target = "setup"
        self._switch_screen(target)

    def _on_human_decision_submitted(self, decision: str, notes: str) -> None:
        payload = {
            "decision": decision,
            "notes": notes,
            "phase": self._current_phase,
            "milestone_id": self._current_milestone_id,
        }
        if not self._sm.send(WorkflowEvent.HUMAN_DECISION_SUBMITTED, payload):
            self._auto_run_screen.append_output("[Workflow] HUMAN_DECISION_SUBMITTED wurde verworfen.")
            return
        self._write_human_decision(decision, notes)
        if decision in ("reject", "modify"):
            phase = self._current_phase
            self._rework_counts[phase] = self._rework_counts.get(phase, 0) + 1
            if self._rework_counts[phase] <= 2:
                self._start_rework(phase)
            else:
                self._auto_run_screen.append_output(
                    f"[Governance] Rework-Limit erreicht für {phase} (2 Versuche). Eskalation erforderlich."
                )
                self._sm.send(WorkflowEvent.HUMAN_DECISION_REQUIRED)

    def _on_human_decision_deferred(self, notes: str) -> None:
        self._write_human_decision("defer", notes)
        self._auto_run_screen.append_output(
            "[Human Decision] Entscheidung aufgeschoben (defer). "
            "Bitte erneut entscheiden: approve / reject / modify / defer"
        )

    def _on_working_submit(self, text: str) -> None:
        words = text.strip().split()
        decision = words[0].lower() if words else ""
        if self._sm.state == WorkflowState.AWAITING_HUMAN:
            if decision not in ("approve", "reject", "modify", "defer"):
                self._auto_run_screen.append_output(
                    "[Fehler] Ungültige Entscheidung. Bitte eingeben: approve / reject / modify / defer"
                )
                return
            notes = text.strip()
            if decision == "defer":
                self._on_human_decision_deferred(notes)
            else:
                self._on_human_decision_submitted(decision, notes)
            self._auto_run_screen.clear_input()
            return
        send_payload = {
            "source": "workflow",
            "message": text,
            "phase": self._current_phase,
            "milestone_id": self._current_milestone_id,
        }
        if not self._sm.send(WorkflowEvent.USER_MESSAGE_SUBMITTED, send_payload):
            self._auto_run_screen.append_output("[Workflow] SENDEN-Event wurde verworfen (ungueltige Nutzdaten).")
            return
        self._auto_run_screen.append_output(f"[User] {text}")
        self._auto_run_screen.clear_input()

    def _send_phase_output_approved(
        self,
        phase_name: str,
        approved_by_human: bool,
        approval_action: str,
    ) -> None:
        payload = {
            "phase": phase_name,
            "milestone_id": self._current_milestone_id,
            "approved_by_human": approved_by_human,
            "approval_action": approval_action,
        }
        if not self._sm.send(WorkflowEvent.PHASE_OUTPUT_APPROVED, payload):
            self._auto_run_screen.append_output(
                f"[Workflow] PHASE_OUTPUT_APPROVED verworfen (phase={phase_name}, state={self._sm.state.value})."
            )

    def _on_working_output_approved(self) -> None:
        phase = self._current_phase
        output = self._auto_run_screen.get_output()
        self._save_phase_output(phase, output)
        if phase == "MONITOR":
            self._write_review_approval("MONITOR", "complete_workflow", output)
            self._on_monitor_output_approved(approved_by_human=True, approval_action="complete_workflow")
        else:
            self._write_review_approval(phase, "phase_approved", output)
            self._send_phase_output_approved(
                phase,
                approved_by_human=True,
                approval_action="phase_approved",
            )

    def _start_rework(self, phase: str) -> None:
        if not self._project_path:
            return
        if self._session_config.get("work_mode") == "Analyse":
            self._metrics["rework_count"] = self._metrics.get("rework_count", 0) + 1
        prompt = build_prompt(
            str(self._project_path), f"{phase}_REWORK",
            self._current_milestone_id,
            profile=self._session_config.get("profile", "standard"),
            rework_attempt=self._rework_counts[phase],
        )
        self._start_ai_run(prompt, phase)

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
            f"decision-notes: \n\n"
            f"--- Governance: approve → weiter; reject/modify → Rework (max. 2); defer → AWAITING_HUMAN bleibt aktiv ---"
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

    def _on_monitor_output_approved(self, approved_by_human: bool, approval_action: str) -> None:
        has_more = self._sm.has_more_milestones
        if self._is_auto_run():
            if has_more:
                self._on_next_milestone()
            else:
                self._finalize_current_milestone_metrics()
                self._send_phase_output_approved(
                    "MONITOR",
                    approved_by_human=approved_by_human,
                    approval_action=approval_action,
                )
            return
        if has_more and approval_action == "complete_workflow":
            # User chose explicit project end in review mode despite remaining milestones.
            self._sm.set_has_more_milestones(False)
        if approval_action != "next_milestone":
            self._finalize_current_milestone_metrics()
        self._send_phase_output_approved(
            "MONITOR",
            approved_by_human=approved_by_human,
            approval_action=approval_action,
        )

    def _on_next_milestone(self) -> None:
        self._finalize_current_milestone_metrics()
        output = self._auto_run_screen.get_output()
        self._save_phase_output("MONITOR", output)
        self._write_review_approval("MONITOR", "next_milestone", output)
        self._completed_milestones += 1
        self._current_milestone_id = f"M{self._completed_milestones + 1}"
        self._sm.set_has_more_milestones(
            self._completed_milestones < self._milestone_count - 1
        )
        for phase in self._phase_data:
            self._phase_data[phase] = ""
        self._rework_counts = {}
        self._auto_run_screen.clear_output()
        self._auto_run_screen.clear_input()
        self._send_phase_output_approved(
            "MONITOR",
            approved_by_human=True,
            approval_action="next_milestone",
        )  # → DISCOVER

    def _on_plan_generate_requested(self) -> None:
        if not self._project_path:
            return
        if self._runner and self._runner.is_running:
            return
        prompt = build_prompt(str(self._project_path), "PLAN", "",
                              profile=self._session_config.get("profile", "standard"))
        if self._runner:
            self._runner.deleteLater()
        self._runner = self._make_runner()
        self._runner.output_line.connect(self._milestones_screen.append_plan)
        self._runner.finished.connect(self._on_plan_runner_finished)
        self._milestones_screen.clear_plan()
        self._milestones_screen.set_running(True)
        self._runner.start(str(self._project_path), prompt)

    def _on_plan_runner_finished(self, exit_code: int) -> None:
        self._milestones_screen.set_running(False)
        if exit_code != 0:
            self._milestones_screen.set_error(
                f"Fehler: AI beendet mit Exit-Code {exit_code}"
            )
            return
        plan_text = self._milestones_screen.get_plan()
        self._milestone_count = _count_milestones(plan_text)
        self._sm.set_has_more_milestones(self._milestone_count > 1)

    def _start_ai_run(self, prompt: str, phase_name: str) -> None:
        if not self._project_path:
            return
        if self._runner:
            self._runner.deleteLater()
        self._runner = self._make_runner()
        run_id = str(uuid4())
        self._active_phase_run_id = run_id
        self._live_phase_output_text = ""
        self._runner.output_line.connect(self._on_phase_output_line)
        if self._session_config.get("work_mode") == "Analyse":
            self._runner.output_line.connect(self._parse_token_line)
        self._runner.finished.connect(
            lambda code, rid=run_id: self._on_runner_finished(code, phase_name, rid)
        )
        # Keep phase output focused on the latest KI response only.
        self._auto_run_screen.clear_output()
        self._auto_run_screen.set_running(True)
        self._runner.start(str(self._project_path), prompt)

    def _start_phase(self, phase_name: str, trigger: dict | None = None) -> None:
        if not self._project_path:
            return
        if self._runner and self._runner.is_running:
            return
        prompt = build_prompt(str(self._project_path), phase_name, self._current_milestone_id,
                              profile=self._session_config.get("profile", "standard"),
                              trigger=trigger)
        self._start_ai_run(prompt, phase_name)

    def _on_phase_output_line(self, line: str) -> None:
        self._auto_run_screen.append_output(line)
        if self._live_phase_output_text:
            self._live_phase_output_text += "\n" + line
        else:
            self._live_phase_output_text = line
        self._refresh_doku_if_visible(self._current_phase, self._live_phase_output_text)

    def _parse_token_line(self, line: str) -> None:
        m = re.search(r'tokens?[:\s]+([0-9,]+)', line, re.IGNORECASE)
        if m:
            try:
                self._metrics["tokens_latest"] = int(m.group(1).replace(",", ""))
            except ValueError:
                pass

    @staticmethod
    def _format_elapsed(ms: int) -> str:
        s = ms // 1000
        if s < 60:
            return f"{s}s"
        return f"{s // 60}m {s % 60:02d}s"

    def _avg_time_str(self, times: list[int]) -> str:
        if not times:
            return "—"
        return self._format_elapsed(sum(times) // len(times))

    def _update_analyze_display(self) -> None:
        total = self._format_elapsed(self._total_timer.elapsed()) \
            if self._total_timer.isValid() else "—"
        phase = self._format_elapsed(self._phase_timer.elapsed()) \
            if self._phase_timer.isValid() else "—"
        milestone = self._format_elapsed(self._milestone_timer.elapsed()) \
            if self._milestone_timer.isValid() else "—"
        tokens = str(self._metrics.get("tokens_latest", 0)) \
            if self._metrics.get("tokens_latest", 0) > 0 else "n/a"
        hd = str(self._metrics.get("hd_count", 0))
        rework = str(self._metrics.get("rework_count", 0))

        all_times: list[int] = (
            self._metrics.get("discover_times", []) +
            self._metrics.get("apply_times", []) +
            self._metrics.get("deploy_times", []) +
            self._metrics.get("monitor_times", [])
        )
        avg_phase   = self._avg_time_str(all_times)
        avg_discover = self._avg_time_str(self._metrics.get("discover_times", []))
        avg_apply    = self._avg_time_str(self._metrics.get("apply_times", []))
        avg_deploy   = self._avg_time_str(self._metrics.get("deploy_times", []))
        avg_monitor  = self._avg_time_str(self._metrics.get("monitor_times", []))
        avg_milestone = self._avg_time_str(self._metrics.get("milestone_times", []))

        self._auto_run_screen.update_analyze(
            total, phase, milestone, tokens, hd, rework,
            avg_phase, avg_discover, avg_apply, avg_deploy, avg_monitor, avg_milestone,
        )

    def _make_runner(self) -> CliRunner:
        coder = self._session_config.get("coder", "Claude")
        return CodexRunner(self) if coder == "Codex" else CliRunner(self)

    def _on_stop_requested(self) -> None:
        if self._runner:
            self._runner.stop()

    def _parse_human_decision_event(self, output: str) -> tuple[bool, dict]:
        marker = "EVENT:HUMAN_DECISION_REQUIRED"
        lines = output.splitlines()
        for idx, line in enumerate(lines):
            if line.strip() != marker:
                continue
            payload: dict = {}
            if idx + 1 < len(lines):
                nxt = lines[idx + 1].strip()
                if nxt.startswith("EVENT_DATA:"):
                    raw = nxt[len("EVENT_DATA:"):].strip()
                    if raw:
                        try:
                            parsed = json.loads(raw)
                            if isinstance(parsed, dict):
                                payload = parsed
                        except json.JSONDecodeError:
                            payload = {}
            return True, payload

        lowered = output.lower()
        legacy = any(t in lowered for t in (
            "human decision required",
            "human-decision required",
            "human_decision required",
            "menschliche entscheidung erforderlich",
        ))
        return legacy, {}

    def _on_runner_finished(self, exit_code: int, phase_name: str, run_id: str | None = None) -> None:
        if run_id is not None and run_id != self._active_phase_run_id:
            self._auto_run_screen.append_output(
                f"[Workflow] Ignoriere veralteten Runner-Callback (run_id={run_id})."
            )
            return
        self._active_phase_run_id = None
        self._live_phase_output_text = ""
        self._auto_run_screen.set_running(False)
        if exit_code != 0:
            self._auto_run_screen.set_error(exit_code)
            return
        if self._session_config.get("work_mode") == "Analyse" and self._phase_timer.isValid():
            key = f"{phase_name.lower()}_times"
            if key in self._metrics:
                self._metrics[key].append(self._phase_timer.elapsed())
        self._save_phase_output(phase_name, self._auto_run_screen.get_output())
        has_hd_trigger, hd_payload = self._parse_human_decision_event(self._auto_run_screen.get_output())
        if self._sm.state != WorkflowState.AWAITING_HUMAN and has_hd_trigger:
            if hd_payload:
                self._auto_run_screen.append_output(
                    f"[Workflow] Human-Decision Trigger erkannt: {json.dumps(hd_payload, ensure_ascii=False)}"
                )
            self._sm.send(WorkflowEvent.HUMAN_DECISION_REQUIRED)
            return
        if self._is_auto_run():
            self._auto_advance(phase_name)

    def _auto_advance(self, phase_name: str) -> None:
        """Automatically transition to next phase. Blocked if Human Decision pending."""
        if self._sm.state == WorkflowState.AWAITING_HUMAN:
            return
        if phase_name == "MONITOR":
            self._on_monitor_output_approved(
                approved_by_human=False,
                approval_action="auto_complete",
            )
        else:
            self._send_phase_output_approved(
                phase_name,
                approved_by_human=False,
                approval_action="auto_advance",
            )

    def _write_review_approval(self, phase: str, action: str, output_text: str) -> None:
        if not self._project_path:
            return
        if self._session_config.get("work_mode") != "Review":
            return
        if not output_text.strip():
            return
        dest = (self._project_path / "docs" / "decisions" /
                f"review-approval-{self._current_milestone_id}-{phase}.md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        output_file = f"docs/decisions/{self._current_milestone_id}-{phase.lower()}-output.md"
        content = (
            "artifact: review-output-approval\n"
            f"milestone: {self._current_milestone_id}\n"
            f"phase: {phase}\n"
            f"action: {action}\n"
            f"approved-by: human\n"
            f"date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            "## evidence\n\n"
            f"- output_file: `{output_file}`\n"
            f"- state: `{self._sm.state.value}`\n"
            f"- output_length: {len(output_text)}\n"
        )
        dest.write_text(content, encoding="utf-8")

    def _save_phase_output(self, phase: str, output_text: str) -> None:
        if not self._project_path or not output_text.strip():
            return
        dest = (self._project_path / "docs" / "decisions" /
                f"{self._current_milestone_id}-{phase.lower()}-output.md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(output_text, encoding="utf-8")
        self._phase_data[phase] = output_text
        self._refresh_doku_if_visible(phase, output_text)

    def _refresh_doku_if_visible(self, phase: str, output_text: str) -> None:
        if self._current_screen != "doku":
            return
        self._doku_screen.set_phase_data(phase, output_text)

    def _finalize_current_milestone_metrics(self) -> None:
        if self._session_config.get("work_mode") != "Analyse":
            return
        milestone_id = self._current_milestone_id
        if milestone_id in self._finalized_milestone_ids:
            return
        if self._active_milestone_timer_id != milestone_id:
            return
        if not self._milestone_timer.isValid():
            return
        self._metrics["milestone_times"].append(self._milestone_timer.elapsed())
        self._finalized_milestone_ids.add(milestone_id)

    def _write_analyse_report(self) -> None:
        if not self._project_path:
            return
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        dest = (self._project_path / "docs" / "decisions" /
                f"analyse-report-{ts}.md")
        dest.parent.mkdir(parents=True, exist_ok=True)

        total = self._format_elapsed(self._total_timer.elapsed()) \
            if self._total_timer.isValid() else "—"
        phase = self._format_elapsed(self._phase_timer.elapsed()) \
            if self._phase_timer.isValid() else "—"
        milestone = self._format_elapsed(self._milestone_timer.elapsed()) \
            if self._milestone_timer.isValid() else "—"
        tokens = str(self._metrics.get("tokens_latest", 0))
        hd = str(self._metrics.get("hd_count", 0))
        rework = str(self._metrics.get("rework_count", 0))

        all_times: list[int] = (
            self._metrics.get("discover_times", []) +
            self._metrics.get("apply_times", []) +
            self._metrics.get("deploy_times", []) +
            self._metrics.get("monitor_times", [])
        )
        avg_phase    = self._avg_time_str(all_times)
        avg_discover = self._avg_time_str(self._metrics.get("discover_times", []))
        avg_apply    = self._avg_time_str(self._metrics.get("apply_times", []))
        avg_deploy   = self._avg_time_str(self._metrics.get("deploy_times", []))
        avg_monitor  = self._avg_time_str(self._metrics.get("monitor_times", []))
        avg_milestone = self._avg_time_str(self._metrics.get("milestone_times", []))

        cfg = self._session_config
        content = (
            f"# DAD-M Analyse Report\n\n"
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"## Session\n\n"
            f"- Milestone: {self._current_milestone_id}\n"
            f"- Coder: {cfg.get('coder', '—')}\n"
            f"- Profile: {cfg.get('profile', '—')}\n"
            f"- Work Mode: {cfg.get('work_mode', '—')}\n\n"
            f"## Timers\n\n"
            f"- Gesamtlaufzeit: {total}\n"
            f"- Letzte Phase-Laufzeit: {phase}\n"
            f"- Aktuelle Milestone-Laufzeit: {milestone}\n\n"
            f"## Metrics\n\n"
            f"- Tokens (letzter Stand): {tokens}\n"
            f"- Human Decisions: {hd}\n"
            f"- Reworks: {rework}\n\n"
            f"## Average Phase Durations\n\n"
            f"- Ø Phase (all): {avg_phase}\n"
            f"- Ø Discover: {avg_discover}\n"
            f"- Ø Apply: {avg_apply}\n"
            f"- Ø Deploy: {avg_deploy}\n"
            f"- Ø Monitor: {avg_monitor}\n"
            f"- Ø Milestone: {avg_milestone}\n"
        )
        dest.write_text(content, encoding="utf-8")

    def _on_abort(self) -> None:
        if self._runner and self._runner.is_running:
            self._runner.stop()
        self._active_phase_run_id = None
        if self._is_auto_run() and self._project_path:
            self._write_analyse_report()
        self._remove_framework()
        self._sm.send(WorkflowEvent.ABORT_WORKFLOW)  # → SETUP
        self._sm.set_work_mode("Review")
        self._project_path = None
        self._session_config = {
            "profile": "standard",
            "coder": "Claude",
            "work_mode": "Review",
            "input_mode": "Fortgeschritten",
        }
        self._live_timer.stop()
        self._metrics = {
            "tokens_latest": 0, "hd_count": 0, "rework_count": 0,
            "discover_times": [], "apply_times": [], "deploy_times": [], "monitor_times": [],
            "milestone_times": [],
        }
        self._active_milestone_timer_id = None
        self._finalized_milestone_ids = set()
        self._auto_run_screen.clear_output()
        self._auto_run_screen.clear_input()
        self._switch_screen("start")

    # ----------------------------------------------------------------- file IO

    def _runtime_sources(self) -> dict[str, Path]:
        root = Path(__file__).parents[2]
        return {
            ".dadm-main-framework": root / ".dadm-main-framework",
            ".codex": root / ".codex",
            ".claude/CLAUDE.md": root / ".claude" / "CLAUDE.md",
        }

    def _copy_runtime_assets(self) -> tuple[bool, str]:
        if not self._project_path:
            return False, "Projektpfad ist nicht gesetzt."
        sources = self._runtime_sources()
        missing = [key for key, src in sources.items() if not src.exists()]
        if missing:
            return False, f"Fehlende Runtime-Quelle(n): {', '.join(missing)}"
        conflicts = [key for key in sources if (self._project_path / key).exists()]
        if conflicts:
            return (
                False,
                "Projektordner enthaelt bereits kritische Runtime-Ziele: "
                + ", ".join(conflicts)
                + ". Bitte leeren Zielordner waehlen oder Dateien manuell entfernen.",
            )
        for rel, src in sources.items():
            dest = self._project_path / rel
            if src.is_dir():
                shutil.copytree(src, dest, dirs_exist_ok=False)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
        return True, ""

    def _remove_framework(self) -> None:
        if not self._project_path:
            return
        targets = [
            self._project_path / ".dadm-main-framework",
            self._project_path / ".codex",
            self._project_path / ".claude",
        ]
        for dest in targets:
            if dest.exists() and dest.is_dir():
                shutil.rmtree(dest)

    def _write_milestone_plan(self, text: str) -> None:
        if not self._project_path:
            return
        dest = self._project_path / "context" / "setup" / "milestone-plan.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(f"# Milestone Plan\n\n{text}\n", encoding="utf-8")

    def _archive_setup_set(self) -> None:
        if not self._project_path:
            return
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        archive_dir = self._project_path / "archive" / f"setup-{ts}"
        files = [
            "context/setup/projectbrief.md",
            "context/setup/boundaries.md",
            "context/setup/milestone-plan.md",
        ]
        self._archive_files(archive_dir, files)

    def _archive_files(self, archive_dir: Path, relative_paths: list[str]) -> None:
        sources = [self._project_path / p for p in relative_paths]
        existing = [s for s in sources if s.exists()]
        if not existing:
            return
        archive_dir.mkdir(parents=True, exist_ok=True)
        for src in existing:
            shutil.copy2(src, archive_dir / src.name)
