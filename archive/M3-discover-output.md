artifact: discover-output
milestone: M3
phase: DISCOVER
status: complete
date: 2026-03-26

---

## Input Summary

- `docs/decisions/M2-monitor-output.md` (closed)
- `context/ui-plan.md` §Discover/Apply/Deploy/Monitor, §Monitor, §Button-Logik, §Festgelegte Produktentscheidungen
- M2 deployed: 4 setup screens functional, state machine with reset_to_setup()

---

## Current-State Summary

| Item | Status |
|---|---|
| `src/ui/screens/phase_screen.py` | missing |
| Placeholders for discover/apply/deploy/monitor | present (main_window) |
| State transitions DISCOVER→APPLY→DEPLOY→MONITOR→COMPLETED | present in state machine |
| `_STATE_TO_SCREEN` for DISCOVER/APPLY/DEPLOY/MONITOR/COMPLETED | present |

---

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Phase screen spec | Input display, Output display, "Input freigeben", "Output bestätigen" | ui-plan.md §Discover/Apply/Deploy/Monitor | present |
| I2 | Monitor extra hint | "Beendet Milestone" label | ui-plan.md §Monitor | present |
| I3 | Product decision | "Nach MONITOR stoppt die UI auf einem Review/Completion Screen" | ui-plan.md §Festgelegte Produktentscheidungen | present |
| I4 | "Zeige Doku" button | Present on all 4 phase screens | ui-plan.md §UI-Must-Haves | present |
| I5 | "Beende Workflow" | Present on all phase screens | ui-plan.md §UI-Must-Haves | present |
| I6 | has_more_milestones flag | StateMachine.set_has_more_milestones() | state_machine.py | present |

---

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Product decision "Nach MONITOR stoppt auf Review/Completion Screen" conflicts with auto-navigate on PHASE_OUTPUT_APPROVED | medium | yes |
| R2 | Doku screen is still a placeholder — "Zeige Doku" will navigate to placeholder (M4 fills it) | info | no |

R1 resolved in Apply: Monitor "Output bestätigen" deferred — completion UI shown first, PHASE_OUTPUT_APPROVED fired only after user confirms next step.

---

## Next Step

Apply: design PhaseScreen interface, Monitor completion flow, main window wiring.
