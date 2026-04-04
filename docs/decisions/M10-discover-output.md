artifact: discover-output
milestone: M10
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M10-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M9-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M9-monitor-output.md)
- Gepruefter Ist-Code:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - [doku_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/doku_screen.py)

## Current-State Summary

- relevant:
  - Screen `Aktuelle Phase` ist vorhanden (Header, Output-Feld, Eingabe, Aktionen inkl. Dokumentation und Beende Workflow).
  - State-Machine-Status wird global sichtbar im Top-Bar-Label angezeigt (`State: <STATE>`).
  - Status wird bei jedem State-Change in `_on_state_changed(...)` aktualisiert.
  - Doku-Navigation ist verdrahtet:
    - `doku_requested` setzt `_pre_doku_screen` und wechselt auf `doku`.
    - `back_requested` kehrt auf den vorherigen Screen zurueck.
  - Beim Oeffnen der Doku werden fehlende Phasenoutputs aus `docs/decisions/{milestone}-{phase}-output.md` nachgeladen.
- relevant, aber lueckig:
  - Labeling ist leicht inkonsistent zur Spezifikation: Eingabe-Button im `Aktuelle Phase` Screen heisst `Abschicken` statt `Senden`.
  - Top-Bar-Statuslabel verwendet englisches Prefix (`State:`) statt konsistenter deutschsprachiger UI-Terminologie.
  - Kein expliziter Nachweis eines interaktiven UI-Live-Tests fuer `Zeige Doku` waehrend laufender Phase.

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Aktuelle-Phase Screen | Output-/Input-Loop, Doku-/Abort-Aktionen | `src/ui/screens/auto_run_screen.py` | present |
| I2 | Statusanzeige Top-Bar | Laufender State sichtbar (`State: ...`) | `src/ui/main_window.py` | present |
| I3 | State-Update Hook | `_on_state_changed` aktualisiert Statuslabel | `src/ui/main_window.py` | present |
| I4 | Doku-Wechsel | `_on_doku_requested` + `_on_back_from_doku` | `src/ui/main_window.py` | present |
| I5 | Doku-Datenbindung | Phasenoutputs in Doku-View geladen | `src/ui/main_window.py`, `src/ui/screens/doku_screen.py` | present |
| I6 | Current-Screen Tracking | `_pre_doku_screen` fuer Ruecknavigation | `src/ui/main_window.py` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | Qt Signals/Slots (`PySide6`) | project local | present |
| D2 | State Machine `state_changed` Signal | project local | present |
| D3 | Persistente Phase-Outputs in `docs/decisions` | stdlib (`Path`) | present |
| D4 | Doku-Screen Daten-API (`set_phase_data`) | project local | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Inkonsistente UI-Begriffe (`Abschicken` vs `Senden`, `State` vs deutscher Begriff) koennen Bedienerwartung senken. | low | no |
| R2 | Ohne interaktiven UI-Live-Test bleibt ein Restrisiko fuer Timing-/Refresh-Effekte bei Doku-Wechsel waehrend laufender Ausgabe. | low | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll der Buttontext im `Aktuelle Phase` Screen auf `Senden` vereinheitlicht werden? | important | human |
| Q2 | Soll das Top-Bar-Statuslabel sprachlich angepasst werden (z. B. `Status:` statt `State:`)? | nice-to-have | human |
| Q3 | Soll ein expliziter UI-E2E-Testfall fuer `Zeige Doku` waehrend aktiver Runner-Ausgabe aufgenommen werden? | nice-to-have | human |

## Next Step

In `M10 Apply` die finalen UI-/Textkonsistenzen und den Testplan festlegen; funktional ist der M10-Kernfluss bereits implementiert.
