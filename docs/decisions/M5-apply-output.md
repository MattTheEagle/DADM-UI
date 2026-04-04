artifact: apply-output
milestone: M5
phase: APPLY
status: complete
date: 2026-04-01

## Input Summary

- Discover-Output: [M5-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M5-discover-output.md)
- M5-Ziel: Milestone-Setup-UI und Setup-Trigger klar und konsistent bereitstellen

## Solution Design

### Zielregel

- Der Einstieg von Modus in Setup ist explizit als Setup-Start erkennbar.
- Der Setup-Screen ist als Milestone-Setup benannt.
- Der funktionale Setup-Trigger (`Senden`) und die Feldstruktur bleiben unveraendert.

### UI/Flow-Design

- `ModusScreen`:
  - Bestatigungsbutton-Label auf `Starte Setup ->`.
  - Event bleibt `modus_confirmed` (keine Event-Vertragsaenderung).
- `SetupScreen`:
  - Header-Titel auf `Milestone Setup`.
  - Output/Input-Anordnung unveraendert.
  - `Senden`-Button unveraendert.
- `MainWindow`:
  - Keine Logikaenderung notwendig; bestehender `modus_confirmed -> _switch_screen("setup")` bleibt.

## Acceptance Criteria

AC-M5-01: Modus-Screen zeigt eine explizite Setup-Start-CTA.
AC-M5-02: Setup-Screen ist als `Milestone Setup` beschriftet.
AC-M5-03: Setup-Flow von Modus nach Setup funktioniert unveraendert.
AC-M5-04: Setup-Eingaben werden weiterhin ueber `Senden` an den naechsten Verarbeitungsschritt uebergeben.

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Reine Label-Aenderungen koennen in nicht getesteten UI-Snapshots auffallen, aber keine Logik beeinflussen. | `low` | no |

## Open TBDs

| # | TBD | Priority | Owner |
|---|---|---|---|
| T1 | Optionaler visueller QA-Lauf fuer Feldproportionen auf kleineren Fenstergroessen. | nice-to-have | human |

## Next Step

In `M5 Deploy` die benannten Label-Aenderungen umsetzen und in `M5 Monitor` den Setup-Triggerfluss gegen AC-M5-01..04 verifizieren.
