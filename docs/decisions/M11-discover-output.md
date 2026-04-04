artifact: discover-output
milestone: M11
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M11-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M10-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M10-monitor-output.md)
- Gepruefter Ist-Code:
  - [doku_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/doku_screen.py)
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)

## Current-State Summary

- relevant:
  - Doku-Screen ist als 2x2-Layout umgesetzt mit vier Feldern: `DISCOVER`, `APPLY`, `DEPLOY`, `MONITOR`.
  - Jede Kachel hat eigenen read-only Output-Bereich mit Placeholder.
  - Ruecknavigation ist vorhanden: Button `← Zurück zum Workflow` emittiert `back_requested`.
  - MainWindow speichert beim Oeffnen den vorherigen Screen in `_pre_doku_screen` und springt beim Zurueck exakt dorthin.
  - Datenbindung je Phase ist vorhanden:
    - Primär aus `self._phase_data`.
    - Fallback-Laden aus `docs/decisions/{milestone}-{phase}-output.md`, wenn In-Memory leer.
- relevant, aber lueckig:
  - Kein explizites Auto-Refresh der Doku-Felder waehrend Doku offen ist und parallel neue Output-Zeilen eintreffen.
  - Kein interaktiver GUI-E2E-Nachweis mit echtem Runner-Output waehrend Doku geoeffnet.

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Doku 2x2 Layout | Zwei Reihen, je zwei Phase-Kacheln | `src/ui/screens/doku_screen.py` | present |
| I2 | Phase-Kacheln | DISCOVER/APPLY/DEPLOY/MONITOR jeweils eigener `QPlainTextEdit` | `src/ui/screens/doku_screen.py` | present |
| I3 | Back Action | `back_requested` Signal + MainWindow Handler | `src/ui/screens/doku_screen.py`, `src/ui/main_window.py` | present |
| I4 | Pre-Screen Tracking | `_pre_doku_screen` speichert Ruecksprungziel | `src/ui/main_window.py` | present |
| I5 | Doku Datenbinding | `set_phase_data(phase, text)` pro Feld | `src/ui/screens/doku_screen.py`, `src/ui/main_window.py` | present |
| I6 | File Fallback | Laden aus `docs/decisions/*-output.md` bei leerem Cache | `src/ui/main_window.py` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | `QPlainTextEdit` / Qt-Layouts | project local | present |
| D2 | In-Memory Cache `_phase_data` | project local | present |
| D3 | Dateisystem-Artefakte in `docs/decisions` | stdlib (`Path`) | present |
| D4 | Screen-Navigation in MainWindow | project local | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Ohne Live-Refresh kann Doku waehrend laengerer Laufzeit veraltete Inhalte zeigen, bis neu geoeffnet wird. | low | no |
| R2 | Ohne interaktiven GUI-E2E-Test bleibt ein kleines Restrisiko fuer Timing-/Fokus-Effekte in der Ruecknavigation. | low | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll Doku-Inhalt waehrend geoeffneter Doku live nachgezogen werden (Polling/Signal-basiert), oder reicht Snapshot beim Oeffnen? | important | human |
| Q2 | Soll die Ruecknavigation immer auf den exakt vorherigen Screen gehen (aktuelles Verhalten), auch wenn sich der State waehrend Doku geaendert hat? | nice-to-have | human |

## Next Step

In `M11 Apply` festlegen, ob Live-Refresh fuer Doku benoetigt ist; falls nein, verbleibt M11 voraussichtlich als leichte Verifikations-/Stabilisierungsaufgabe fuer Deploy.
