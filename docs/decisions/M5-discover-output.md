artifact: discover-output
milestone: M5
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M5-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M4-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M4-monitor-output.md)
- Gepruefte Module:
  - [modus_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/modus_screen.py)
  - [setup_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/setup_screen.py)
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)

## Current-State Summary

- relevant:
  - Der Flow `Modus -> Setup` ist vorhanden (`_on_modus_confirmed` wechselt auf `setup`).
  - Setup-Screen besitzt grosses Outputfeld, kleineres Inputfeld und `Senden`-Button.
  - `send_requested` transportiert Eingaben aus dem Setup-Screen in MainWindow.
- relevant, leicht uneinheitlich vor Deploy:
  - CTA auf Modus-Screen war generisch (`Weiter`) statt explizitem `Starte Setup`.
  - Setup-Header lautete generisch `Setup` statt `Milestone Setup`.

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Modus Confirm Action | bestaetigt Auswahl und startet naechsten Screen | `src/ui/screens/modus_screen.py` | present |
| I2 | Setup Screen Switch | `_on_modus_confirmed` -> `_switch_screen("setup")` | `src/ui/main_window.py` | present |
| I3 | Setup Output Pane | grosses read-only Outputfeld | `src/ui/screens/setup_screen.py` | present |
| I4 | Setup Input Pane | kleineres Eingabefeld unter Output | `src/ui/screens/setup_screen.py` | present |
| I5 | Send Trigger | `Senden`-Button emittiert `send_requested` | `src/ui/screens/setup_screen.py` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | PySide6 Signal-Slot Mechanik | `>=6.5.0` | present |
| D2 | MainWindow zentraler Screen-Switch | n/a | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Uneinheitliche CTA-/Header-Benennung kann Setup-Intent fuer Nutzer weniger klar machen. | `low` | no |
| R2 | GUI-Proportionen (gross/klein) sind statisch definiert, aber nicht per Visual-Test automatisiert verifiziert. | `low` | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll die CTA im Modus-Screen explizit `Starte Setup` heissen? | important | resolved_human |
| Q2 | Soll der Setup-Header explizit `Milestone Setup` heissen? | important | resolved_human |

## Next Step

In `M5 Apply` den Modus-CTA-Text und Setup-Header final festlegen und in `M5 Deploy` UI-konsistent umsetzen.
