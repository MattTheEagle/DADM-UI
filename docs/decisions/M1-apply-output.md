artifact: apply-output
milestone: M1
phase: APPLY
status: complete
date: 2026-03-26

---

## Input Summary

- `docs/decisions/M1-discover-output.md` (closed)
- R1 resolved: PySide6 6.10.2 present at system level for Python 3.14.3
- `context/ui-plan.md` — state list, event list, sidebar items, dark theme spec

---

## Solution Design

### Component overview

```
src/
  main.py              — QApplication entry point
  state_machine.py     — WorkflowState, WorkflowEvent, StateMachine
  ui/
    __init__.py
    main_window.py     — MainWindow(QMainWindow)
    widgets/
      __init__.py
      sidebar.py       — Sidebar(QWidget)
    screens/
      __init__.py      — 9 placeholder QWidgets for M1
```

### state_machine.py

```
WorkflowState(Enum)       — 9 values from ui-plan.md
WorkflowEvent(Enum)       — 13 values from ui-plan.md

TRANSITIONS: dict[WorkflowState, dict[WorkflowEvent, WorkflowState]]
  — static table covering all normal transitions
  — excludes: ABORT_WORKFLOW, TIMEOUT, HUMAN_DECISION_*, MONITOR special case

StateMachine(QObject)
  state: WorkflowState                     property, read-only
  state_changed: Signal(object, object)    emits (old, new) after every transition
  _return_state: WorkflowState | None      saved on HUMAN_DECISION_REQUIRED
  _has_more_milestones: bool               flag for MONITOR branch

  send(event) -> bool
    calls _resolve(event)
    if None: return False
    update _state, emit state_changed, return True

  set_has_more_milestones(bool)

  _resolve(event) -> WorkflowState | None
    ABORT_WORKFLOW       → SETUP (always, clears _return_state)
    TIMEOUT              → CONNECTION_TIMEOUT
    HUMAN_DECISION_REQUIRED → save current state, return AWAITING_HUMAN
    HUMAN_DECISION_SUBMITTED + AWAITING_HUMAN → return _return_state
    MONITOR + PHASE_OUTPUT_APPROVED → DISCOVER or COMPLETED based on flag
    else: look up TRANSITIONS table
```

### sidebar.py

```
NAV_ITEMS: list[tuple[str, str]]
  — [("start","Start"), ("projektbrief","Projektbrief"), ..., ("doku","Doku")]
  — 9 items in order

Sidebar(QWidget)
  fixed width: 160 px
  layout: QVBoxLayout, no margins, spacing 0
  top: QLabel "DAD-M" — blue (#89b4fa), bold, centered, 16px padding
  items: 9 × QLabel, left-aligned, 16px left padding, 10px top/bottom
  _items: dict[str, QLabel]

  set_active(key: str)
    active item:  color #cdd6f4, bold, bg #313244, 3px left border #89b4fa
    others:       color #6c7086, normal weight, no bg, no border
```

### main_window.py

```
DARK_STYLE: str
  QMainWindow, QWidget:   bg #1e1e2e, color #cdd6f4
  QPushButton:            bg #313244, border #45475a, radius 4px, padding 6/12
  QPushButton:hover:      bg #45475a
  QPushButton:disabled:   bg #1e1e2e, color #585b70
  QLabel:                 color #cdd6f4
  QLineEdit, QTextEdit:   bg #313244, border #45475a, radius 4px, padding 4px
  QFrame[frameShape="4"]: color #313244  (vertical separator)

SCREEN_KEYS: list[str]  — 9 items matching NAV_ITEMS keys

STATE_TO_SCREEN: dict[WorkflowState, str]
  SETUP              → "start"
  PLAN_REVIEW        → "milestones"
  DISCOVER           → "discover"
  APPLY              → "apply"
  DEPLOY             → "deploy"
  MONITOR            → "monitor"
  COMPLETED          → "monitor"
  AWAITING_HUMAN     → (no switch — stays on current screen)
  CONNECTION_TIMEOUT → (no switch — stays on current screen)

MainWindow(QMainWindow)
  min size: 1024 × 700
  title: "DAD-M Framework"

  _sm: StateMachine
  _sidebar: Sidebar
  _stack: QStackedWidget        — one placeholder QWidget per screen
  _stack_index: dict[str, int]  — key → stack index
  _state_label: QLabel          — shows "State: <value>"
  _current_screen: str          — tracks active key

  _build_central()
    QVBoxLayout:
      _build_top_bar()   — QHBoxLayout: bold title | stretch | _state_label
      separator          — QFrame horizontal line
      _build_body()      — QHBoxLayout: _sidebar | vertical separator | _stack

  _connect()
    _sm.state_changed → on_state_changed

  on_state_changed(old, new)
    update _state_label text
    if new in STATE_TO_SCREEN: switch_screen(STATE_TO_SCREEN[new])

  switch_screen(key: str)
    set _current_screen = key
    _stack.setCurrentIndex(_stack_index[key])
    _sidebar.set_active(key)
```

### main.py

```
QApplication(sys.argv)
  setApplicationName("DAD-M Framework")
  setStyleSheet(DARK_STYLE)

MainWindow()
  show()
sys.exit(app.exec())
```

---

## Acceptance Criteria

```
AC-M1-01: python3 src/main.py launches without traceback.
AC-M1-02: Window title is "DAD-M Framework"; background is dark (#1e1e2e).
AC-M1-03: Sidebar shows all 9 nav items; "start" is highlighted on launch.
AC-M1-04: StateMachine.send(WorkflowEvent.SETUP_COMPLETED) returns True and emits
          state_changed with old=SETUP, new=PLAN_REVIEW.
AC-M1-05: StateMachine.send(WorkflowEvent.HUMAN_DECISION_REQUIRED) from DISCOVER
          transitions to AWAITING_HUMAN; subsequent HUMAN_DECISION_SUBMITTED
          returns to DISCOVER.
AC-M1-06: StateMachine.send(WorkflowEvent.ABORT_WORKFLOW) from any state returns SETUP.
AC-M1-07: MONITOR + PHASE_OUTPUT_APPROVED → DISCOVER when has_more_milestones=True;
          → COMPLETED when False.
```

---

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | PySide6 6.10.2 / Python 3.14 — resolved, confirmed | ~~medium~~ | resolved |
| R2 | Dark stylesheet applied at QApplication level affects all widgets | low | no |

---

## Open TBDs

None.

---

## Next Step

Deploy: create `requirements.txt`, then `src/state_machine.py`, `src/ui/widgets/sidebar.py`,
`src/ui/main_window.py`, `src/main.py` in that order.
