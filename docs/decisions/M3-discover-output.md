artifact: discover-output
milestone: M3
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- Milestone-Definition M3 aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M2-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M2-monitor-output.md)
- Gepruefter Code:
  - [modus_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/modus_screen.py)
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)

## Current-State Summary

- relevant:
  - Modus-Screen bietet `Analyse` als UI-Option.
  - Bestaetigter Modus wird als `work_mode` in MainWindow-Session gespeichert.
  - MainWindow nutzt gespeicherten `work_mode` an mehreren Folgestellen (Screen-Setup, Analyse-Panel, Timer-Logik).
  - Legacy-Eingangswert `Analyze` wird auf `Analyse` normalisiert.
- unclear:
  - Runtime-E2E fuer "Modus bleibt nach mehreren Screenwechseln erhalten" wurde nicht per GUI-Test automatisiert verifiziert.

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Modus-Optionen | Enthalten `Review`, `Auto Run`, `Analyse` | `src/ui/screens/modus_screen.py` | present |
| I2 | Config-Emission | `modus_confirmed` liefert `work_mode` an MainWindow | `src/ui/screens/modus_screen.py` | present |
| I3 | Mode-Normalisierung | `Analyze` -> `Analyse` | `src/ui/main_window.py` | present |
| I4 | Session-Speicherung | `_session_config` speichert gewaehlten Modus | `src/ui/main_window.py` | present |
| I5 | Folgeverwendung | `work_mode` steuert Analyse-/Review-Verhalten | `src/ui/main_window.py` | present |
| I6 | Screen-Modussetzung | `set_work_mode()` uebernimmt Wert fuer Working-Screen | `src/ui/screens/auto_run_screen.py` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | PySide6 Signals/Widgets | `>=6.5.0` | present |
| D2 | In-Memory Session-State (`_session_config`) | n/a | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Ohne UI-E2E bleibt die Persistenz ueber alle realen Nutzerpfade nur statisch abgesichert. | `low` | no |
| R2 | Legacy-Inputs mit `Analyze` koennen weiterhin auftauchen; Normalisierung muss daher bestehen bleiben. | `low` | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll fuer M3 zusaetzlich ein kleiner GUI-Smoke-Test fuer Modus-Persistenz eingefuehrt werden? | important | human |

## Next Step

In `M3 Apply` die Endregel definieren: `Analyse` ist kanonischer Zustand in UI und intern; Legacy `Analyze` wird nur noch an den Grenzen normalisiert.
