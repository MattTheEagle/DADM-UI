artifact: discover-output
milestone: M2
phase: DISCOVER
status: complete
date: 2026-03-26

---

## Input Summary

- `docs/decisions/M1-monitor-output.md` (closed)
- `context/ui-plan.md` — screen specs, button logic, file system actions
- `.dadm-main-framework/framework/core/bootstrap.md` — required field list
- Runtime: `find context/setup/` → only `scope.md` present (no projectbrief/boundaries files)
- Runtime: `find src/ui/screens/` → only `__init__.py` (no screen files)

---

## Current-State Summary

| Item | Status |
|---|---|
| `src/state_machine.py` | present — no `reset_to_setup()` method |
| `src/ui/main_window.py` | present — placeholder screens only |
| `src/ui/screens/__init__.py` | present (empty) |
| `src/ui/screens/start_screen.py` | missing |
| `src/ui/screens/projektbrief_screen.py` | missing |
| `src/ui/screens/boundaries_screen.py` | missing |
| `src/ui/screens/milestones_screen.py` | missing |
| `context/setup/projectbrief.md` | missing — will be written by UI |
| `context/setup/boundaries.md` | missing — will be written by UI |
| `archive/` | missing — created on demand |

---

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Start screen spec | Folder picker, hint text, "Starte Projekt" gated on path | ui-plan.md §Start | present |
| I2 | Projektbrief fields | 6 required fields from bootstrap.md | ui-plan.md + bootstrap.md | present |
| I3 | Boundaries fields | 6 required fields from bootstrap.md | ui-plan.md + bootstrap.md | present |
| I4 | Milestones screen spec | Editable plan field, 4 buttons | ui-plan.md §Milestones | present |
| I5 | File system actions | projectbrief.md + boundaries.md writes; archive on change | ui-plan.md §Dateisystem-Aktionen | present |
| I6 | Button logic | Enable/disable rules per screen; exact wording in German | ui-plan.md §Button-Logik | present |
| I7 | "Beende Workflow" | Present on all screens except Start; fires ABORT_WORKFLOW | ui-plan.md §UI-Must-Haves | present |

---

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | M1 foundation (state machine + main window) | closed | present |
| D2 | PySide6 QFileDialog, QScrollArea | 6.10.2 | present |

---

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | STATE_TO_SCREEN[SETUP]="start" would auto-navigate to Start on ABORT — must be overridden | low | no |
| R2 | No state machine transition exists for "go back from PLAN_REVIEW to SETUP" | medium | yes |

R2: `reset_to_setup()` method must be added to StateMachine before Deploy.

---

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Where is milestone plan saved? (not specified in ui-plan.md file system section) | important | agent |

Q1 resolved: save to `context/setup/milestone-plan.md` on "Plan bestätigen".

---

## Next Step

Apply: design screen layouts, signal interfaces, file formats, and main window wiring.
