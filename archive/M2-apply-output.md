artifact: apply-output
milestone: M2
phase: APPLY
status: complete
date: 2026-03-26

---

## Input Summary

- `docs/decisions/M2-discover-output.md` (closed)
- R2 resolved: add `reset_to_setup()` to StateMachine
- Q1 resolved: milestone plan saved to `context/setup/milestone-plan.md`

---

## Solution Design

### Architecture note

SETUP-state navigation (Start → Projektbrief → Boundaries) is UI-level only.
`_STATE_TO_SCREEN[SETUP]` is set to `None` — the main window drives all SETUP
navigation manually. State machine only fires on: SETUP_COMPLETED, ABORT_WORKFLOW,
PLAN_APPROVED, PLAN_REVISION_REQUESTED.

### StateMachine additions

```
reset_to_setup() -> None
  directly sets _state = SETUP, clears _return_state
  emits state_changed(old, SETUP)
  used only for "Projektbrief ändern" / "Boundaries ändern" from Milestones
```

### File formats

projectbrief.md:
```
# Project Brief
name: <value>
goal: <value>
end_state: <value>
tech: <value>
timeframe: <value>
non_goals: <value>
```

boundaries.md:
```
# Boundaries
may_change: <value>
off_limits: <value>
dependencies: <value>
network: <value>
proofs: <value>
milestone_size: <value>
```

milestone-plan.md: raw text from QPlainTextEdit, prepended with "# Milestone Plan\n\n"

Archive path: `archive/setup-YYYYMMDD-HHMMSS/`
- "Projektbrief ändern" archives: projectbrief.md, boundaries.md (if exists), milestone-plan.md (if exists)
- "Boundaries ändern" archives: boundaries.md (if exists), milestone-plan.md (if exists)

### Screen interfaces

```
StartScreen(QWidget)
  project_started: Signal(str)              path of selected folder
  _selected_path: str | None
  _choose_folder() → QFileDialog.getExistingDirectory
  _on_start() → emit project_started

ProjektbriefScreen(QWidget)
  boundaries_step_requested: Signal(dict)   {"name","goal","end_state","tech","timeframe","non_goals"}
  abort_requested: Signal()
  FIELDS: list[tuple[key, label, multiline]]
  _widgets: dict[str, QLineEdit | QPlainTextEdit]
  populate(data: dict) → fills fields from dict
  get_data() → dict
  _update_next_btn() → enable if all fields non-empty

BoundariesScreen(QWidget)
  setup_completed: Signal(dict)             {"may_change","off_limits","dependencies","network","proofs","milestone_size"}
  back_to_projektbrief: Signal()
  abort_requested: Signal()
  [same field structure as ProjektbriefScreen]

MilestonesScreen(QWidget)
  plan_approved: Signal(str)                plan text
  plan_revision_requested: Signal()
  back_to_projektbrief: Signal()
  back_to_boundaries: Signal()
  abort_requested: Signal()
  set_plan(text: str)
  get_plan() → str
```

### Main window additions

```
_project_path: Path | None
_projektbrief_data: dict | None
_boundaries_data: dict | None

New signal handlers:
  _on_project_started(path: str)
    set _project_path, switch_screen("projektbrief")
    if _projektbrief_data: _projektbrief_screen.populate(_projektbrief_data)

  _on_projektbrief_saved(data: dict)
    _projektbrief_data = data
    _write_projectbrief(data)
    switch_screen("boundaries")
    if _boundaries_data: _boundaries_screen.populate(_boundaries_data)

  _on_boundaries_saved(data: dict)
    _boundaries_data = data
    _write_boundaries(data)
    sm.send(SETUP_COMPLETED)  → PLAN_REVIEW → _switch_screen("milestones")

  _on_plan_approved(plan_text: str)
    _write_milestone_plan(plan_text)
    sm.send(PLAN_APPROVED)  → DISCOVER → _switch_screen("discover")

  _on_plan_revision_requested()
    sm.send(PLAN_REVISION_REQUESTED)  → stays PLAN_REVIEW

  _on_back_to_projektbrief()         [from Boundaries or Milestones]
    _archive_projektbrief_set()
    if from Milestones: sm.reset_to_setup()
    switch_screen("projektbrief")

  _on_back_to_boundaries()           [from Milestones]
    _archive_boundaries_set()
    sm.reset_to_setup()
    switch_screen("boundaries")

  _on_abort()
    sm.send(ABORT_WORKFLOW)  → SETUP
    _project_path = _projektbrief_data = _boundaries_data = None
    switch_screen("start")

File I/O helpers (all paths relative to _project_path):
  _write_projectbrief(data)    → context/setup/projectbrief.md
  _write_boundaries(data)      → context/setup/boundaries.md
  _write_milestone_plan(text)  → context/setup/milestone-plan.md
  _archive_projektbrief_set()  → archive/setup-<ts>/ with all 3 files if present
  _archive_boundaries_set()    → archive/setup-<ts>/ with boundaries + plan if present
```

---

## Acceptance Criteria

```
AC-M2-01: Start screen shown on launch; "Starte Projekt" disabled until folder selected.
AC-M2-02: After folder selection and "Starte Projekt", Projektbrief screen is shown.
AC-M2-03: "Boundaries festlegen" is disabled until all 6 Projektbrief fields are non-empty.
AC-M2-04: Clicking "Boundaries festlegen" writes context/setup/projectbrief.md and shows Boundaries screen.
AC-M2-05: "Erstelle Milestone Plan" is disabled until all 6 Boundaries fields are non-empty.
AC-M2-06: Clicking "Erstelle Milestone Plan" writes context/setup/boundaries.md, state → PLAN_REVIEW, shows Milestones.
AC-M2-07: "Plan bestätigen" writes context/setup/milestone-plan.md, state → DISCOVER.
AC-M2-08: "Projektbrief ändern" from Milestones archives existing files, resets state to SETUP, shows Projektbrief.
AC-M2-09: "Beende Workflow" from any non-Start screen fires ABORT_WORKFLOW, shows Start.
AC-M2-10: State label updates correctly on every state transition.
```

---

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | QFileDialog may block on Wayland without DISPLAY set | low | no |
| R2 | archive/ created lazily — no pre-creation needed | info | no |

---

## Open TBDs

None.

---

## Next Step

Deploy: add `reset_to_setup()` to state_machine.py, create 4 screen files, update main_window.py.
