artifact: discover-output
milestone: M4
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M4-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M3-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M3-monitor-output.md)
- Gepruefte Navigation/Screens:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [modus_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/modus_screen.py)
  - [setup_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/setup_screen.py)
  - [milestones_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/milestones_screen.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - [doku_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/doku_screen.py)

## Current-State Summary

- relevant:
  - Zentrale Navigation erfolgt ueber `MainWindow._switch_screen(...)`.
  - `Beende Workflow` ist bereits auf `Setup`, `Setup - Milestones` und `Aktuelle Phase` vorhanden und an `_on_abort` gebunden.
  - `_on_abort` fuehrt konsistent zur Rueckkehr auf `start`.
  - Doku-Ruecksprung (`Zurueck zum Workflow`) ist implementiert.
- relevant, aber lueckig fuer M4-Ziel:
  - `Modus`-Screen hat aktuell keinen `Beende Workflow`-Button.
  - `Dokumentation`-Screen hat aktuell keinen `Beende Workflow`-Button.
- unclear:
  - Ob auf `Modus` zusaetzlich ein Rueckweg zu `start` gewuenscht ist oder nur globales `Beende Workflow`.

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Navigation Hub | Screenwechsel via `_switch_screen` | `src/ui/main_window.py` | present |
| I2 | Global Abort Handler | `_on_abort` stoppt Workflow und wechselt zu `start` | `src/ui/main_window.py` | present |
| I3 | Setup Abort Binding | `abort_requested -> _on_abort` | `src/ui/main_window.py`, `src/ui/screens/setup_screen.py` | present |
| I4 | Milestones Abort Binding | `abort_requested -> _on_abort` | `src/ui/main_window.py`, `src/ui/screens/milestones_screen.py` | present |
| I5 | Working Abort Binding | `abort_requested -> _on_abort` | `src/ui/main_window.py`, `src/ui/screens/auto_run_screen.py` | present |
| I6 | Modus Abort UI | `Beende Workflow`-Button | `src/ui/screens/modus_screen.py` | missing |
| I7 | Doku Abort UI | `Beende Workflow`-Button | `src/ui/screens/doku_screen.py` | missing |
| I8 | Doku Return | `back_requested -> _on_back_from_doku` | `src/ui/main_window.py`, `src/ui/screens/doku_screen.py` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | PySide6 Signal-Slots | `>=6.5.0` | present |
| D2 | MainWindow zentrale Event-Verdrahtung | n/a | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | M4-Akzeptanzkriterium "Beende Workflow auf allen Nicht-Start-Screens" ist aktuell nicht erfuellt (Modus + Doku fehlen). | `medium` | yes |
| R2 | Uneinheitliche Header-Aktionen koennen zu inkonsistentem Nutzerverhalten fuehren. | `low` | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll `Dokumentation` gleichzeitig `Zurueck zum Workflow` und `Beende Workflow` im Header anzeigen? | important | human |

## Next Step

In `M4 Apply` die Header-Standardisierung fuer `Modus` und `Dokumentation` festlegen und beide Screens auf den globalen Abort-Flow (`_on_abort`) anbinden.
