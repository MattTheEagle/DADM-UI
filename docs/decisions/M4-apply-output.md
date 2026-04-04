artifact: apply-output
milestone: M4
phase: APPLY
status: complete
date: 2026-04-01

## Input Summary

- Discover-Output: [M4-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M4-discover-output.md)
- M4-Ziel: verlaessliche Navigation + globaler `Beende Workflow`-Pfad auf allen Nicht-Start-Screens

## Solution Design

### Zielregel

- Jeder Nicht-Start-Screen besitzt einen sichtbaren `Beende Workflow`-Button.
- Alle `Beende Workflow`-Buttons senden einheitlich `abort_requested`.
- `MainWindow` verarbeitet diese Signale zentral ueber `_on_abort` und wechselt immer auf `start`.

### Screen-Design fuer M4

- `Modus`-Screen:
  - Header bekommt zusaetzlichen Button `Beende Workflow`.
  - Neues Signal `abort_requested = Signal()` analog zu den anderen Screens.
  - Button ist direkt mit `abort_requested.emit` verdrahtet.
- `Dokumentation`-Screen:
  - Header zeigt beide Aktionen:
    - `Zurueck zum Workflow`
    - `Beende Workflow`
  - Neues Signal `abort_requested = Signal()`.
  - `Zurueck` bleibt unveraendert auf `back_requested`.
  - `Beende Workflow` wird separat auf `abort_requested` verdrahtet.
- `MainWindow`-Wiring:
  - `self._modus_screen.abort_requested.connect(self._on_abort)`
  - `self._doku_screen.abort_requested.connect(self._on_abort)`

### Navigation-Kontrakt nach Umsetzung

- Start -> Modus -> Setup -> Milestones -> Aktuelle Phase -> Dokumentation
- Von jedem Nicht-Start-Screen gilt:
  - `Beende Workflow` -> `_on_abort` -> `start`
- Speziell Dokumentation:
  - `Zurueck zum Workflow` -> letzter Workflow-Screen
  - `Beende Workflow` -> `start`

## Acceptance Criteria

AC-M4-01: `Beende Workflow` ist auf `Modus`, `Setup`, `Setup - Milestones`, `Aktuelle Phase`, `Dokumentation` sichtbar.
AC-M4-02: Klick auf `Beende Workflow` fuehrt von jedem Nicht-Start-Screen konsistent zu `start`.
AC-M4-03: `Dokumentation` behaelt zusaetzlich `Zurueck zum Workflow` ohne Regression.

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Falls Header-Reihenfolge inkonsistent wird, kann die Nutzerfuehrung uneinheitlich wirken. | `low` | no |
| R2 | Doppelverdrahtung von Signalen kann Mehrfachaufrufe von `_on_abort` erzeugen, falls versehentlich doppelt verbunden wird. | `medium` | yes |

## Open TBDs

| # | TBD | Priority | Owner |
|---|---|---|---|
| T1 | Finale Header-Reihenfolge auf `Dokumentation` (Zurueck links, Abbruch rechts) im UI-Review bestaetigen. | important | human |

## Next Step

In `M4 Deploy` `abort_requested` in `Modus` und `Dokumentation` implementieren und im `MainWindow` auf `_on_abort` verdrahten.
