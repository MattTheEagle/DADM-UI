artifact: discover-output
milestone: M8
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M8-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M7-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M7-monitor-output.md)
- Gepruefter Ist-Code:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)

## Current-State Summary

- relevant:
  - Review-Modus verhindert Auto-Fortschritt: `_on_runner_finished` ruft `_auto_advance(...)` nur auf, wenn `_is_auto_run()` true ist.
  - In Review sind in Nicht-Monitor-Phasen die Buttons so konfiguriert, dass `Nächste Phase` sichtbar ist und Phasenwechsel ueber `output_approved` erfolgt.
  - In Monitor-Phase zeigt die UI im Review-Modus entweder:
    - `Workflow abschließen` (wenn kein weiterer Milestone), oder
    - `Nächsten Milestone starten` (wenn weitere Milestones vorhanden).
  - Human-Decision-Eingaben sind in Review-Modus nur im Zustand `AWAITING_HUMAN` aktiv.
- relevant, aber lueckig:
  - Review-Freigabe-Logik ist vor allem UI-gesteuert; in der State Machine gibt es keinen expliziten Review-Guard.
  - Im Monitor mit weiteren Milestones wird der Wechsel ueber `next_milestone_requested` ausgelost, nicht ueber denselben `output_approved`-Pfad wie in anderen Phasen.
  - Damit ist der Freigabevertrag semantisch uneinheitlich (`Output bestaetigen` vs. `Naechsten Milestone starten`).

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Review-Modus-Erkennung | `_is_auto_run()` trennt Review von Auto/Analyse | `src/ui/main_window.py` | present |
| I2 | Review Auto-Advance Guard | Kein automatischer Phasenwechsel in Review | `src/ui/main_window.py` | present |
| I3 | Phase-Approve Signal | `output_approved` loest Freigabe fuer Phase aus | `src/ui/screens/auto_run_screen.py`, `src/ui/main_window.py` | present |
| I4 | Monitor-Endoptionen UI | `Workflow abschließen` vs `Nächsten Milestone starten` | `src/ui/screens/auto_run_screen.py` | present |
| I5 | Next-Milestone-Pfad | eigener Handler `_on_next_milestone` statt `output_approved` | `src/ui/main_window.py` | present |
| I6 | State-Transition auf Approve | `PHASE_OUTPUT_APPROVED` mit Payload-Guard | `src/state_machine.py` | present |
| I7 | Human-Decision Guard (Review) | Eingabe in Review nur bei `AWAITING_HUMAN` | `src/ui/screens/auto_run_screen.py`, `src/ui/main_window.py` | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Review-Freigabe ist nicht zentral (State Machine), sondern UI-zentriert; alternative Aufrufer koennten Guards umgehen. | medium | yes |
| R2 | Monitor-Freigabe ist fuer `has_more_milestones=true` semantisch vom restlichen `Output bestaetigen`-Pfad getrennt. | medium | yes |
| R3 | Kein dedizierter Nachweis, dass Monitor-Auswahl explizit als menschliche Freigabe protokolliert wird (nur Transition + UI-Aktion). | low | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll in Monitor (mit weiteren Milestones) die Aktion `Nächsten Milestone starten` intern als `Output bestaetigen`-Freigabe vereinheitlicht werden? | blocking | human |
| Q2 | Soll der Review-Guard zusaetzlich in der State Machine verankert werden (z. B. Mode-aware Gate), oder reicht UI-Gating? | important | human |
| Q3 | Soll fuer Review-Freigaben ein explizites Freigabe-Artefakt je Phase erzeugt werden? | nice-to-have | human |

## Next Step

In `M8 Apply` den Review-Freigabevertrag vereinheitlichen: konsistente Freigabe-Events je Phase (inkl. Monitor-Endoptionen), plus optionaler zentraler Guard in der State Machine.
