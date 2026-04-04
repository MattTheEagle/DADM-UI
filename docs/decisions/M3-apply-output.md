artifact: apply-output
milestone: M3
phase: APPLY
status: complete
date: 2026-04-01

## Input Summary

- Discover-Output: [M3-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M3-discover-output.md)
- M3-Ziel: Modusbenennung `Analyse` konsistent in UI und internem Zustand

## Solution Design

### Zielregel

- Kanonischer Work-Mode-Wert ist `Analyse`.
- `Analyze` wird nur als Legacy-Eingang akzeptiert und direkt in `Analyse` normalisiert.

### Komponentenvertrag

- `ModusScreen`:
  - bietet `Analyse` in `_WORK_MODES`.
  - liefert `work_mode` via `modus_confirmed`.
- `MainWindow`:
  - normalisiert eingehenden `work_mode` via `_normalize_work_mode`.
  - speichert normalisierten Wert in `_session_config`.
  - liest denselben Wert fuer Folge-Logik und Screen-Uebergaben.
- `AutoRunScreen`:
  - speichert intern ebenfalls nur normalisierten Wert.
  - Analyse-Panel aktiv nur bei `Analyse`.

### Deploy-Umfang

- gezielte Korrektur in `AutoRunScreen.set_work_mode()`:
  - internen Zustand auf `Analyse` normalisieren
  - Analyse-Panel-Bedingung auf kanonischen Wert reduzieren

## Acceptance Criteria

AC-M3-01: UI-Modusliste zeigt `Analyse` statt `Analyze`.
AC-M3-02: Gespeicherter Session-Wert fuer Analyse-Modus ist `Analyse`.
AC-M3-03: Working-Screen verwendet intern den normalisierten Wert `Analyse`.
AC-M3-04: Modus bleibt ueber Screenwechsel konsistent im Session-State verwendbar.

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Ohne UI-E2E-Run basiert AC-M3-04 auf statischer Verifikation der Datenfluesse. | `low` | no |

## Open TBDs

| # | TBD | Priority | Owner |
|---|---|---|---|
| T1 | Optionaler GUI-Smoke-Test fuer Modus-Persistenz (Start -> Modus -> Setup -> Working). | important | human |

## Next Step

In `M3 Deploy` die Normalisierung im `AutoRunScreen` umsetzen und danach in `M3 Monitor` AC-M3-01..04 verifizieren.
