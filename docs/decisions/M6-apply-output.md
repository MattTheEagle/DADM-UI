artifact: apply-output
milestone: M6
phase: APPLY
status: complete
date: 2026-04-01

## Input Summary

- Discover-Output: [M6-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M6-discover-output.md)
- Human-Entscheidungen:
  - Q1: Triggerpunkt Runtime-Kopie bei `Starte Setup`
  - Q2: Konfliktstrategie Option A (`hartes Abbrechen`)
  - Q3: Coder-spezifischer Kontext:
    - Claude -> `.claude/CLAUDE.md`
    - Codex -> `.codex/AGENTS.md`

## Solution Design

### Runtime-Initialisierung beim Setup-Start

- In `MainWindow._on_modus_confirmed`:
  - Nach Session-Config-Update wird `_copy_runtime_assets()` aufgerufen.
  - Bei Fehler: `QMessageBox.critical(...)`, kein Screenwechsel.
  - Bei Erfolg: normaler Wechsel auf `setup`.

### Konfliktstrategie A (hart)

- `_copy_runtime_assets()` bleibt strikt:
  - fehlende Quellen -> Fehler
  - vorhandene Zielpfade -> Fehler
  - kein stilles Ueberschreiben

### Coder-spezifischer Setup-Kontext

- In `build_prompt(..., phase=\"SETUP\")`:
  - `coder` wird als Parameter uebergeben.
  - Claude-Pfad: `.claude/CLAUDE.md`
  - Codex-Pfad: `.codex/AGENTS.md` (mit optionalem Fallback auf `.codex/codex.md`)
  - Inhalt wird als Kontextblock an den Setup-Prompt angehaengt.

## Acceptance Criteria

AC-M6-01: Bei `Starte Setup` wird Runtime-Kopie vor Setup-Screen-Start ausgefuehrt.
AC-M6-02: Bei Konflikten/fehlenden Quellen wird Setup hart mit klarer Fehlermeldung abgebrochen.
AC-M6-03: Setup-Prompt enthaelt Coder-spezifischen Kontext (`CLAUDE.md` oder `AGENTS.md`).
AC-M6-04: Setup startet nur bei erfolgreicher Initialisierung.

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Harte Abbruchstrategie kann bei bestehenden Projektordnern zu haeufigeren Nutzerabbruechen fuehren. | `low` | no |
| R2 | Coder-Kontextdateien koennen leer/unerwartet formatiert sein; Prompt bleibt dann funktional, aber mit reduziertem Zusatzkontext. | `low` | no |

## Open TBDs

| # | TBD | Priority | Owner |
|---|---|---|---|
| T1 | Optionaler spaeterer "Force Setup"-Pfad fuer bewusstes Ueberschreiben. | important | human |

## Next Step

In `M6 Deploy` Trigger, Fehlermeldung und Coder-Kontext einbauen; danach in `M6 Monitor` gegen AC-M6-01..04 verifizieren.
