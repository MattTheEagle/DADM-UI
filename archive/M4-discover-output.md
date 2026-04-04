artifact: discover-output
milestone: M4
phase: DISCOVER
status: complete
date: 2026-03-26

---

## Input Summary

- `docs/decisions/M3-monitor-output.md` (closed)
- `context/ui-plan.md` §Doku, §Human Decision, §Beende Workflow, §Festgelegte Produktentscheidungen
- `.dadm-main-framework/framework/templates/human-decision-record.md` — file format
- `.dadm-main-framework/governance/guardrails.md` — trigger conditions

---

## Current-State Summary

| Item | Status |
|---|---|
| `src/ui/screens/doku_screen.py` | missing |
| `src/ui/widgets/human_decision_dialog.py` | missing |
| Doku nav target | present (placeholder in stack) |
| "Beende Workflow" on phase screens | present (M3) |
| "Beende Workflow" on setup screens | present (M2) |
| `docs/decisions/` folder | present |

---

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Doku screen spec | 4 sections (Discover/Apply/Deploy/Monitor), each shows Input+Output, "Zurück zum Workflow" | ui-plan.md §Doku | present |
| I2 | Human Decision spec | Displays last artifact, input field, "Sende Entscheidung" | ui-plan.md §Human Decision | present |
| I3 | Human Decision file path | `docs/decisions/human-decision-[milestone-id]-[phase].md` | ui-plan.md §Human Decision | present |
| I4 | Human Decision template | 12-field YAML block | human-decision-record.md | present |
| I5 | AWAITING_HUMAN state | Already in state machine; HUMAN_DECISION_REQUIRED / HUMAN_DECISION_SUBMITTED | state_machine.py | present |
| I6 | "Zurück zum Workflow" | Returns to active workflow screen (_current_screen before doku) | ui-plan.md §Button-Logik | present |
| I7 | Doku is read-only | Fixed product decision | ui-plan.md §Festgelegte Produktentscheidungen | present |

---

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Doku screen reads phase Input/Output from main window memory — data must be passed in | low | no |
| R2 | Human Decision dialog: milestone-id tracking not yet implemented — use placeholder "M?" for now | low | no |
| R3 | "Beende Workflow" already present on all non-Start screens; no gap | info | no |

---

## Next Step

Apply: design DokuScreen, HumanDecisionDialog, main window integration for both.
