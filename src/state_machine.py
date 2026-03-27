from enum import Enum
from PySide6.QtCore import QObject, Signal


class WorkflowState(Enum):
    SETUP = "SETUP"
    PLAN_REVIEW = "PLAN_REVIEW"
    DISCOVER = "DISCOVER"
    APPLY = "APPLY"
    DEPLOY = "DEPLOY"
    MONITOR = "MONITOR"
    COMPLETED = "COMPLETED"
    AWAITING_HUMAN = "AWAITING_HUMAN"
    CONNECTION_TIMEOUT = "CONNECTION_TIMEOUT"


class WorkflowEvent(Enum):
    START_PROJECT = "START_PROJECT"
    SETUP_COMPLETED = "SETUP_COMPLETED"
    PLAN_REVISION_REQUESTED = "PLAN_REVISION_REQUESTED"
    PLAN_APPROVED = "PLAN_APPROVED"
    PHASE_INPUT_READY = "PHASE_INPUT_READY"
    PHASE_INPUT_APPROVED = "PHASE_INPUT_APPROVED"
    PHASE_OUTPUT_READY = "PHASE_OUTPUT_READY"
    PHASE_OUTPUT_APPROVED = "PHASE_OUTPUT_APPROVED"
    HUMAN_DECISION_REQUIRED = "HUMAN_DECISION_REQUIRED"
    HUMAN_DECISION_SUBMITTED = "HUMAN_DECISION_SUBMITTED"
    ABORT_WORKFLOW = "ABORT_WORKFLOW"
    TIMEOUT = "TIMEOUT"


_TRANSITIONS: dict[WorkflowState, dict[WorkflowEvent, WorkflowState]] = {
    WorkflowState.SETUP: {
        WorkflowEvent.SETUP_COMPLETED: WorkflowState.PLAN_REVIEW,
    },
    WorkflowState.PLAN_REVIEW: {
        WorkflowEvent.PLAN_REVISION_REQUESTED: WorkflowState.PLAN_REVIEW,
        WorkflowEvent.PLAN_APPROVED: WorkflowState.DISCOVER,
    },
    WorkflowState.DISCOVER: {
        WorkflowEvent.PHASE_INPUT_APPROVED: WorkflowState.DISCOVER,
        WorkflowEvent.PHASE_OUTPUT_APPROVED: WorkflowState.APPLY,
    },
    WorkflowState.APPLY: {
        WorkflowEvent.PHASE_INPUT_APPROVED: WorkflowState.APPLY,
        WorkflowEvent.PHASE_OUTPUT_APPROVED: WorkflowState.DEPLOY,
    },
    WorkflowState.DEPLOY: {
        WorkflowEvent.PHASE_INPUT_APPROVED: WorkflowState.DEPLOY,
        WorkflowEvent.PHASE_OUTPUT_APPROVED: WorkflowState.MONITOR,
    },
    WorkflowState.MONITOR: {
        WorkflowEvent.PHASE_INPUT_APPROVED: WorkflowState.MONITOR,
        # PHASE_OUTPUT_APPROVED handled dynamically below
    },
    WorkflowState.COMPLETED: {
        WorkflowEvent.START_PROJECT: WorkflowState.SETUP,
    },
    WorkflowState.CONNECTION_TIMEOUT: {},
    WorkflowState.AWAITING_HUMAN: {},
}


class StateMachine(QObject):
    state_changed = Signal(object, object)  # (old: WorkflowState, new: WorkflowState)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._state = WorkflowState.SETUP
        self._return_state: WorkflowState | None = None
        self._has_more_milestones = False

    @property
    def state(self) -> WorkflowState:
        return self._state

    def set_has_more_milestones(self, value: bool) -> None:
        self._has_more_milestones = value

    def send(self, event: WorkflowEvent) -> bool:
        next_state = self._resolve(event)
        if next_state is None:
            return False
        old_state = self._state
        self._state = next_state
        self.state_changed.emit(old_state, next_state)
        return True

    def reset_to_setup(self) -> None:
        """Force state back to SETUP for setup editing (Projektbrief/Boundaries ändern)."""
        old = self._state
        self._state = WorkflowState.SETUP
        self._return_state = None
        self.state_changed.emit(old, WorkflowState.SETUP)

    def _resolve(self, event: WorkflowEvent) -> WorkflowState | None:
        s = self._state

        if event == WorkflowEvent.ABORT_WORKFLOW:
            self._return_state = None
            return WorkflowState.SETUP

        if event == WorkflowEvent.TIMEOUT:
            return WorkflowState.CONNECTION_TIMEOUT

        if event == WorkflowEvent.HUMAN_DECISION_REQUIRED:
            self._return_state = s
            return WorkflowState.AWAITING_HUMAN

        if event == WorkflowEvent.HUMAN_DECISION_SUBMITTED and s == WorkflowState.AWAITING_HUMAN:
            target = self._return_state or WorkflowState.SETUP
            self._return_state = None
            return target

        if s == WorkflowState.MONITOR and event == WorkflowEvent.PHASE_OUTPUT_APPROVED:
            return WorkflowState.DISCOVER if self._has_more_milestones else WorkflowState.COMPLETED

        return _TRANSITIONS.get(s, {}).get(event)
