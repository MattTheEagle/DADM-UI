artifact: deploy-output
milestone: M1
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Basis: [M1-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M1-apply-output.md)
- Human-Entscheidungen vor Deploy:
  - Doku-Button-Label: `Dokumentation`
  - Repo-Cleanup (`.pyc`): freigegeben

## implementation_summary

- Work-Mode-Konvergenz auf `Analyse` umgesetzt:
  - Modusauswahl zeigt `Analyse` statt `Analyze`.
  - MainWindow normalisiert Altwert `Analyze` -> `Analyse` fuer Rueckwaertskompatibilitaet.
  - Auto-Run-Checks und Analyse-Reporting nutzen `Analyse`.
- UI-Label- und Header-Anpassungen umgesetzt:
  - Working-Header auf `Aktuelle Phase`.
  - Doku-Button auf `Dokumentation`.
- Setup-Kopie erweitert und abgesichert:
  - Kopiert nun `.dadm-main-framework`, `.codex`, `.claude/CLAUDE.md`.
  - Konfliktregel: bei vorhandenen Zielpfaden wird abgebrochen und Fehlerdialog gezeigt.
- Freigegebener Cleanup umgesetzt:
  - `src/**/__pycache__/*.pyc` entfernt.

## files_changed

- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [modus_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/modus_screen.py)
- [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
- [M1-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M1-deploy-output.md)

## proofs

- Syntax-Check erfolgreich:
  - `python3 -m py_compile src/ui/main_window.py src/ui/screens/modus_screen.py src/ui/screens/auto_run_screen.py`
- Cleanup verifiziert:
  - `find src -type f -path '*/__pycache__/*' -name '*.pyc' | wc -l` -> `0`
- String-/Wiring-Check:
  - `rg` bestaetigt `Dokumentation`-Button und `Aktuelle Phase`-Header in `auto_run_screen.py`
  - `rg` bestaetigt Runtime-Kopierquellen `.codex` und `.claude/CLAUDE.md` in `main_window.py`

## acceptance_checklist

- [x] AC-M1-01: Klassifizierung in `weiterverwenden`/`umschreiben`/`loeschen` liegt vor (Discover + Apply).
- [x] AC-M1-02: Zielverantwortungen der Umschreibungs-Module sind spezifiziert und teilweise umgesetzt.
- [x] AC-M1-03: Eventfluss bleibt intakt; Mode-Normalisierung und Screen-Wiring sind konsistent.
- [x] AC-M1-04: Setup-Kopie umfasst `.dadm-main-framework`, `.codex`, `.claude/CLAUDE.md` inkl. Konfliktabbruch.
- [x] AC-M1-05: Freigegebener `.pyc`-Loeschumfang wurde ausgefuehrt.

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M1-discover-output.md` | immutable |
| apply-output | `docs/decisions/M1-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M1-deploy-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | `prompt_builder.py` wurde in M1 nicht strukturell refaktoriert; Trigger-Vertrag ist nur indirekt abgesichert. | medium |
| R2 | Konfliktregel beim Projektstart bricht hart ab; UX fuer Merge-/Overwrite-Optionen fehlt. | low |
| R3 | Rueckwaertskompatibilitaet fuer Altwert `Analyze` ist nur beim Modus-Confirm normalisiert. | low |

## next_step

M2 Discover starten und den Prompt-Builder-/Event-Vertrag gezielt auf `MILESTONE_PLAN_SAVED` und `PHASE_CHANGED` vertiefen.
