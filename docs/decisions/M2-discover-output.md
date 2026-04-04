artifact: discover-output
milestone: M2
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- Milestone-Definition M2 aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorheriger Abschluss aus [M1-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M1-monitor-output.md)
- Relevanter Ist-Code:
  - [start_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/start_screen.py)
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)

## Current-State Summary

- relevant:
  - Startscreen-Text ist fachlich vorhanden: "Bitte waehle einen Ordner fuer dein Projekt aus.".
  - `Starte Projekt` ist initial deaktiviert und wird erst nach erfolgreicher Ordnerauswahl aktiviert.
  - Klick auf `Starte Projekt` emittiert `project_started(path)`.
  - MainWindow verarbeitet `project_started` und wechselt bei Erfolg auf den Modus-Screen.
- relevant, aber abweichend von M2-Constraint:
  - Beim Projektstart wird vor dem Wechsel auf Modus bereits `_copy_runtime_assets()` ausgefuehrt.
  - M2-Constraint lautet: "Keine Setup-Kopiervorgaenge in diesem Meilenstein."
- unclear:
  - Ob M2-Constraint nach M1-Entscheidung weiterhin strikt gelten soll oder durch den bereits umgesetzten M1-Deploy bewusst vorgezogen wurde.

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Startscreen Hinweistext | Nutzerhinweis zur Ordnerauswahl | `src/ui/screens/start_screen.py` | present |
| I2 | Startbutton Guard | `Starte Projekt` initial disabled, wird nach Pfadwahl aktiviert | `src/ui/screens/start_screen.py` | present |
| I3 | Project-Start Signal | Signal `project_started(str)` beim Startklick | `src/ui/screens/start_screen.py` | present |
| I4 | Start Handler | `MainWindow._on_project_started` verarbeitet Startsignal | `src/ui/main_window.py` | present |
| I5 | Modus-Navigation | Wechsel nach `modus` bei erfolgreichem Start | `src/ui/main_window.py` | present |
| I6 | Runtime-Copy im Start | `_copy_runtime_assets()` wird beim Start direkt aufgerufen | `src/ui/main_window.py` | present |
| I7 | Fehlerdialog | Fehler bei Runtime-Copy zeigt `QMessageBox.critical` | `src/ui/main_window.py` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | PySide6 (UI Widgets, Signals) | `>=6.5.0` | present |
| D2 | Dateisystem-Zugriff (Path/shutil) | stdlib | present |
| D3 | Verfuegbarkeit der Runtime-Quellen (`.dadm-main-framework`, `.codex`, `.claude/CLAUDE.md`) | unknown | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | M2-Constraint "keine Setup-Kopiervorgaenge" steht im Konflikt zum aktuell aktiven Start-Flow mit `_copy_runtime_assets()`. | `medium` | yes |
| R2 | Bei fehlenden Runtime-Quellen blockiert der Projektstart trotz gueltiger Ordnerwahl (UX-Risiko fuer M2-Ziel "kontrollierter Einstieg"). | `medium` | yes |
| R3 | Pfadvalidierung basiert auf `QFileDialog.getExistingDirectory`; Sonderfaelle (Netzlaufwerk/Rechte) sind nur indirekt abgedeckt. | `low` | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll M2 die Runtime-Kopie aus dem Start-Flow herausziehen (strict nach Plan), oder bleibt der bereits eingefuehrte M1-Ansatz bestehen? | blocking | human |
| Q2 | Falls Runtime-Kopie im Start bleibt: soll M2 den Scope textlich an den Ist-Flow anpassen, um Plan/Konfiguration konsistent zu halten? | important | human |

## Next Step

In `M2 Apply` die verbindliche Zielregel fuer den Projektstart festlegen: entweder strictes Start-only-Guarding ohne Kopie oder beibehaltene Start-Kopie mit expliziter Scope-Korrektur.
