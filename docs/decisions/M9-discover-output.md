artifact: discover-output
milestone: M9
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M9-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M8-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M8-monitor-output.md)
- Gepruefter Ist-Code:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)

## Current-State Summary

- relevant:
  - Auto-Run/Analyse wird zentral ueber `_is_auto_run()` bestimmt (`Auto Run`, `Analyse`).
  - Nach erfolgreichem Runner-Ende steuert `_on_runner_finished()` in Auto/Analyse automatisch via `_auto_advance(...)` in die Folgephase.
  - Human-Decision-Stop ist implementiert: bei Trigger im Output wird `HUMAN_DECISION_REQUIRED` gesendet und Auto-Advance abgebrochen.
  - In `AWAITING_HUMAN` blockiert `_auto_advance(...)` explizit jede weitere automatische Transition.
  - Monitor-Autofluss ist vorhanden: `MONITOR` fuehrt in Auto/Analyse zu naechstem Milestone oder Projektabschluss.
- stabilisiert durch M7/M8:
  - Event-Payload-Validierung und Idempotenz-Guard in `StateMachine.send(...)`.
  - Review-Guard beeinflusst Auto/Analyse nicht negativ (`approved_by_human=False` ist dort erlaubt).
- relevant, aber lueckig:
  - Human-Decision-Erkennung basiert auf String-Matching im Output und ist damit sprach-/promptfragil.
  - Es gibt keinen expliziten Runner-Session-Token pro Phase; bei unerwarteten/spaeten Events ist Schutz primaer indirekt.

## Auto-Run Flow (Ist)

| Step | Trigger | Handler | Guard | Result |
|---|---|---|---|---|
| 1 | State enters phase (`DISCOVER/APPLY/DEPLOY/MONITOR`) | `_on_state_changed` | `old != AWAITING_HUMAN` | `_start_phase(...)` startet Runner |
| 2 | Runner finished exit 0 | `_on_runner_finished` | Exit-Code + optional HD-Trigger-Check | Output gespeichert |
| 3 | No HD trigger and mode auto/analyse | `_auto_advance` | blockiert bei `AWAITING_HUMAN` | `PHASE_OUTPUT_APPROVED` mit `approved_by_human=False` |
| 4a | Non-monitor phase | `_send_phase_output_approved` | Payload/Idempotenz-Guard | naechste Phase |
| 4b | Monitor phase | `_on_monitor_output_approved` | `has_more_milestones` | `DISCOVER` oder `COMPLETED` |
| stop | HD trigger in output | `_on_runner_finished` -> `HUMAN_DECISION_REQUIRED` | sofortiger `return` | Workflow stoppt in `AWAITING_HUMAN` |

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Auto/Analyse Mode Gate | `_is_auto_run()` entscheidet automatische Transitionen | `src/ui/main_window.py` | present |
| I2 | Auto-Advance Engine | `_auto_advance(...)` sendet Folgefreigaben | `src/ui/main_window.py` | present |
| I3 | HD Stop Detection | `_output_has_human_decision_trigger()` stringbasiert | `src/ui/main_window.py` | present |
| I4 | Awaiting-Human Block | Keine Auto-Advance bei `AWAITING_HUMAN` | `src/ui/main_window.py` | present |
| I5 | Transition Contract Guard | Payload- und Idempotenzpruefung in `send(...)` | `src/state_machine.py` | present |
| I6 | Monitor Milestone Fork | `has_more_milestones` steuert `DISCOVER` vs `COMPLETED` | `src/state_machine.py`, `src/ui/main_window.py` | present |
| I7 | UI Controls by Mode | Buttons in Auto/Analyse ohne manuelle Freigabepflicht | `src/ui/screens/auto_run_screen.py` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | State Machine Event-API (`send(event, payload)`) | project local | present |
| D2 | Runner lifecycle (`start`, `finished`, `stop`) | project local | present |
| D3 | Output persistence (`docs/decisions/*-output.md`) | stdlib (`Path`) | present |
| D4 | Session config (`work_mode`) | project local | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | HD-Trigger per String-Matching kann falsch-negativ/falsch-positiv reagieren. | medium | yes |
| R2 | Bei unerwarteten Mehrfach-Callbacks auf Runner-Ebene gibt es keinen expliziten Phase-Run-Identifier. | medium | yes |
| R3 | Auto/Analyse erlaubt `submit_requested` weiterhin; User-Input wird geloggt, aber nicht in laufende Phase eingespeist. Erwartung kann abweichen. | low | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll der HD-Stop von String-Matching auf strukturiertes Trigger-Signal (z. B. Eventmarker im Output) umgestellt werden? | blocking | human |
| Q2 | Soll pro `_start_phase` ein `run_id` eingefuehrt werden, damit spaete `finished`-Events sicher ignoriert werden koennen? | important | human |
| Q3 | Soll `submit_requested` in Auto/Analyse deaktiviert oder explizit als "nur Notiz" gekennzeichnet werden? | nice-to-have | human |

## Next Step

In `M9 Apply` die Steuerlogik fuer Auto-Run/Analyse formalisieren: robustes HD-Stop-Signal, optionaler `run_id`-Guard gegen Race-Conditions und klares Verhalten von User-Submit in Auto/Analyse.
