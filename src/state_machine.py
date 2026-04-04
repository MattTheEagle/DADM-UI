from enum import Enum
import json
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


class WorkflowEvent(Enum):
    USER_MESSAGE_SUBMITTED = "USER_MESSAGE_SUBMITTED"
    SETUP_COMPLETED = "SETUP_COMPLETED"
    PLAN_REVISION_REQUESTED = "PLAN_REVISION_REQUESTED"
    PLAN_APPROVED = "PLAN_APPROVED"
    MILESTONE_PLAN_SAVED = "MILESTONE_PLAN_SAVED"
    PHASE_CHANGED = "PHASE_CHANGED"
    PHASE_OUTPUT_APPROVED = "PHASE_OUTPUT_APPROVED"
    HUMAN_DECISION_REQUIRED = "HUMAN_DECISION_REQUIRED"
    HUMAN_DECISION_SUBMITTED = "HUMAN_DECISION_SUBMITTED"
    ABORT_WORKFLOW = "ABORT_WORKFLOW"


_TRANSITIONS: dict[WorkflowState, dict[WorkflowEvent, WorkflowState]] = {
    WorkflowState.SETUP: {
        WorkflowEvent.SETUP_COMPLETED: WorkflowState.PLAN_REVIEW,
    },
    WorkflowState.PLAN_REVIEW: {
        WorkflowEvent.PLAN_REVISION_REQUESTED: WorkflowState.PLAN_REVIEW,
        WorkflowEvent.PLAN_APPROVED: WorkflowState.DISCOVER,
    },
    WorkflowState.DISCOVER: {
        WorkflowEvent.PHASE_OUTPUT_APPROVED: WorkflowState.APPLY,
    },
    WorkflowState.APPLY: {
        WorkflowEvent.PHASE_OUTPUT_APPROVED: WorkflowState.DEPLOY,
    },
    WorkflowState.DEPLOY: {
        WorkflowEvent.PHASE_OUTPUT_APPROVED: WorkflowState.MONITOR,
    },
    WorkflowState.MONITOR: {
        # PHASE_OUTPUT_APPROVED handled dynamically below
    },
    WorkflowState.COMPLETED: {},
    WorkflowState.AWAITING_HUMAN: {},
}


class StateMachine(QObject):
    state_changed = Signal(object, object)  # (old: WorkflowState, new: WorkflowState)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._state = WorkflowState.SETUP
        self._return_state: WorkflowState | None = None
        self._has_more_milestones = False
        self._work_mode = "Review"
        self._last_event_signature: tuple[str, str, str] | None = None

    @property
    def state(self) -> WorkflowState:
        return self._state

    @property
    def has_more_milestones(self) -> bool:
        return self._has_more_milestones

    def set_has_more_milestones(self, value: bool) -> None:
        self._has_more_milestones = value

    def set_work_mode(self, mode: str) -> None:
        self._work_mode = mode

    def send(self, event: WorkflowEvent, payload: dict | None = None) -> bool:
        payload = payload or {}
        if not self._validate_payload(event, payload):
            return False
        signature = self._event_signature(event, payload)
        if self._is_duplicate(event, signature):
            return False

        next_state = self._resolve(event)
        if next_state is None:
            return False
        old_state = self._state
        self._last_event_signature = signature
        if next_state == old_state:
            return True
        self._state = next_state
        self.state_changed.emit(old_state, next_state)
        return True

    def reset_to_setup(self) -> None:
        """Force state back to SETUP for setup editing (Projektbrief/Boundaries ändern)."""
        old = self._state
        self._state = WorkflowState.SETUP
        self._return_state = None
        self._last_event_signature = None
        self.state_changed.emit(old, WorkflowState.SETUP)

    def _event_signature(self, event: WorkflowEvent, payload: dict) -> tuple[str, str, str]:
        frozen_payload = json.dumps(payload, sort_keys=True, ensure_ascii=True, default=str)
        return (self._state.value, event.value, frozen_payload)

    def _is_duplicate(self, event: WorkflowEvent, signature: tuple[str, str, str]) -> bool:
        if event not in {WorkflowEvent.PHASE_OUTPUT_APPROVED, WorkflowEvent.HUMAN_DECISION_SUBMITTED}:
            return False
        return self._last_event_signature == signature

    @staticmethod
    def _is_non_empty_string(value: object) -> bool:
        return isinstance(value, str) and bool(value.strip())

    def _validate_payload(self, event: WorkflowEvent, payload: dict) -> bool:
        if event == WorkflowEvent.USER_MESSAGE_SUBMITTED:
            return (
                self._is_non_empty_string(payload.get("source"))
                and self._is_non_empty_string(payload.get("message"))
                and self._is_non_empty_string(payload.get("phase"))
                and self._is_non_empty_string(payload.get("milestone_id"))
            )

        if event == WorkflowEvent.MILESTONE_PLAN_SAVED:
            return (
                self._is_non_empty_string(payload.get("path"))
                and isinstance(payload.get("milestone_count"), int)
                and payload.get("milestone_count", 0) >= 1
            )

        if event == WorkflowEvent.PHASE_CHANGED:
            return (
                self._is_non_empty_string(payload.get("from_state"))
                and self._is_non_empty_string(payload.get("to_state"))
                and self._is_non_empty_string(payload.get("phase"))
                and self._is_non_empty_string(payload.get("milestone_id"))
            )

        if event == WorkflowEvent.PHASE_OUTPUT_APPROVED:
            phase = payload.get("phase")
            approved_by_human = payload.get("approved_by_human")
            if not isinstance(approved_by_human, bool):
                return False
            if self._work_mode == "Review" and not approved_by_human:
                return False
            return (
                self._is_non_empty_string(phase)
                and self._is_non_empty_string(payload.get("milestone_id"))
                and self._is_non_empty_string(payload.get("approval_action"))
                and phase == self._state.value
            )

        if event == WorkflowEvent.HUMAN_DECISION_SUBMITTED:
            decision = payload.get("decision")
            return (
                decision in {"approve", "reject", "modify", "defer"}
                and isinstance(payload.get("notes"), str)
                and self._is_non_empty_string(payload.get("phase"))
                and self._is_non_empty_string(payload.get("milestone_id"))
            )

        return True

    def _resolve(self, event: WorkflowEvent) -> WorkflowState | None:
        s = self._state

        if event in {
            WorkflowEvent.USER_MESSAGE_SUBMITTED,
            WorkflowEvent.MILESTONE_PLAN_SAVED,
            WorkflowEvent.PHASE_CHANGED,
        }:
            return s

        if event == WorkflowEvent.ABORT_WORKFLOW:
            self._return_state = None
            return WorkflowState.SETUP

        if event == WorkflowEvent.HUMAN_DECISION_REQUIRED:
            self._return_state = s
            self._last_event_signature = None
            return WorkflowState.AWAITING_HUMAN

        if event == WorkflowEvent.HUMAN_DECISION_SUBMITTED and s == WorkflowState.AWAITING_HUMAN:
            target = self._return_state or WorkflowState.SETUP
            self._return_state = None
            return target

        if s == WorkflowState.MONITOR and event == WorkflowEvent.PHASE_OUTPUT_APPROVED:
            return WorkflowState.DISCOVER if self._has_more_milestones else WorkflowState.COMPLETED

        return _TRANSITIONS.get(s, {}).get(event)
