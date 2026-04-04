artifact: deploy-output
milestone: M6
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M6-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M6-apply-output.md)
- Festgelegte Regeln:
  - Runtime-Kopie bei `Starte Setup`
  - Konfliktstrategie A (hart abbrechen)
  - Coder-Kontext Claude/Codex in Setup-Prompt

## implementation_summary

- Setup-Start-Trigger umgesetzt:
  - `_on_modus_confirmed` ruft `_copy_runtime_assets()` vor `setup`-Screenwechsel auf.
  - Bei Fehler zeigt UI `QMessageBox.critical(\"Starte Setup fehlgeschlagen\", ...)`.
- Konfliktstrategie beibehalten:
  - `_copy_runtime_assets()` verwendet bestehende strikte Fehlerpfade.
- Runtime-Quellpfad korrigiert:
  - `_runtime_sources()` nutzt den korrekten Repo-Root via `Path(__file__).parents[2]`.
- Coder-Kontext in Prompt Builder umgesetzt:
  - `build_prompt(..., phase=\"SETUP\")` akzeptiert `coder`.
  - Claude: Kontext aus `.claude/CLAUDE.md`.
  - Codex: Kontext aus `.codex/AGENTS.md` (Fallback `.codex/codex.md`).
  - Kontext wird als eigener Block in den Setup-Prompt eingefuegt.
- MainWindow uebergibt `coder` beim ersten Setup-Promptbau.

## files_changed

- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
- [M6-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M6-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/ui/main_window.py src/bridge/prompt_builder.py` (ok)
- Trigger-/Fehlerpfad:
  - `rg` bestaetigt `_copy_runtime_assets()` in `_on_modus_confirmed`
  - `rg` bestaetigt Fehlerdialog `Starte Setup fehlgeschlagen`
- Runtime-Initialisierung (Laufzeit-Dry-Run):
  - `PYTHONPATH=src:src/ui python3 ...` prueft `_copy_runtime_assets()` mit Temp-Ordner:
    - leeres Ziel: erfolgreich kopiert (`.dadm-main-framework`, `.codex`, `.claude/CLAUDE.md`)
    - Konflikt auf `.codex`: harter Abbruch mit Konfliktmeldung
- Coder-Kontext:
  - Prompt-Dry-Run fuer `Claude` und `Codex` bestaetigt `Coder:`-Zeile und den jeweiligen Kontextblock

## acceptance_checklist

- [x] AC-M6-01: Runtime-Kopie wird bei `Starte Setup` ausgefuehrt.
- [x] AC-M6-02: Konflikte/fehlende Quellen brechen Setup mit klarer Fehlermeldung ab.
- [x] AC-M6-03: Setup-Prompt enthaelt Coder-spezifischen Kontext.
- [x] AC-M6-04: Setup-Screen wird nur bei erfolgreicher Initialisierung gestartet.

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M6-discover-output.md` | immutable |
| apply-output | `docs/decisions/M6-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M6-deploy-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Harte Abbruchstrategie erfordert saubere Zielordner und kann in bestehenden Projekten haeufiger manuelle Aufraeumschritte erzeugen. | low |

## next_step

M6 Monitor ausfuehren und den Runtime-Initialisierungsfluss sowie Coder-Kontext final validieren.
