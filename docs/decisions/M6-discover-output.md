artifact: discover-output
milestone: M6
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M6-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M5-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M5-monitor-output.md)
- Gepruefter Ist-Code:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
  - [setup_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/setup_screen.py)

## Current-State Summary

- relevant:
  - Eine robuste Kopierfunktion ist vorhanden: `_copy_runtime_assets()` fuer
    `.dadm-main-framework`, `.codex`, `.claude/CLAUDE.md`.
  - Die Kopierfunktion prueft fehlende Quellen und Konflikte im Zielordner.
  - Setup-Flow nutzt bereits `build_prompt(..., phase=\"SETUP\")`.
  - `build_prompt` liest fuer `SETUP` direkt aus
    `root/.dadm-main-framework/runtime/AI_BIOS.md` und Bootstrap-Card.
- relevant, aber lueckig:
  - `_copy_runtime_assets()` ist aktuell ungenutzt (kein Aufrufpfad im MainWindow).
  - Damit ist nicht garantiert, dass die fuer `SETUP` benoetigten Runtime-Dateien
    im gewaehlten Projektordner existieren.
  - Modusabhaengiges Laden von `.codex/AGENTS.md` bzw. `.claude/CLAUDE.md` ist
    im aktiven Setup-Ablauf nicht explizit umgesetzt.
- unclear:
  - Gewuenschter exakter Triggerpunkt fuer die Runtime-Kopie (bei `Starte Setup`,
    bei erstem `Senden`, oder eigener Preflight-Schritt).

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Runtime-Quellen Mapping | Definiert Quellen fuer `.dadm-main-framework`, `.codex`, `.claude/CLAUDE.md` | `src/ui/main_window.py` | present |
| I2 | Runtime-Kopierfunktion | Kopiert Dateien/Verzeichnisse mit Konflikt-/Missing-Checks | `src/ui/main_window.py` | present |
| I3 | Runtime-Kopieraufruf | Aktive Nutzung der Kopierfunktion im Flow | `src/ui/main_window.py` | missing |
| I4 | Setup Prompt Builder | Erstellt `SETUP`-Prompts inkl. AI_BIOS-Inhalt | `src/bridge/prompt_builder.py` | present |
| I5 | SETUP Runtime Read | Liest `root/.dadm-main-framework/runtime/AI_BIOS.md` | `src/bridge/prompt_builder.py` | present |
| I6 | Coder-Auswahl | `CodexRunner`/`CliRunner` wird je Modus verwendet | `src/ui/main_window.py` | present |
| I7 | AGENTS/CLAUDE Laden | Explizites Laden von `.codex/AGENTS.md` oder `.claude/CLAUDE.md` im Setup-Fluss | `src/ui/main_window.py`, `src/bridge/prompt_builder.py` | missing |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | Dateisystem-Operationen (`Path`, `shutil`) | stdlib | present |
| D2 | Vorhandensein lokaler Quellen `.dadm-main-framework`, `.codex`, `.claude/CLAUDE.md` | unknown | present |
| D3 | Verfuegbarkeit Zielordner-Schreibrechte | unknown | unclear |
| D4 | CLI-Runner (Claude/Codex) fuer Setup-Dialog | unknown | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | `SETUP` kann ohne vorherige Runtime-Kopie mit leerem/fehlendem AI_BIOS-Kontext laufen. | `high` | yes |
| R2 | Fehlender definierter Trigger fuer Kopierlogik erzeugt inkonsistente Initialisierung je Projektordner. | `medium` | yes |
| R3 | Modusabhaengiges Laden (`AGENTS.md` vs `CLAUDE.md`) ist nicht explizit im Setup-Vertrag kodiert. | `medium` | yes |
| R4 | Strikte Konfliktpolitik (Abbruch bei vorhandenen Zielen) kann Nutzerfluss unterbrechen, ist aber sicherheitsseitig nachvollziehbar. | `low` | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll Runtime-Kopie bei `Starte Setup` oder beim ersten `Senden` ausgefuehrt werden? | blocking | human |
| Q2 | Soll bei Konflikten ein hartes Abbrechen bleiben oder ein expliziter Merge-/Ueberschreibdialog vorgesehen werden? | important | human |
| Q3 | Wie genau soll das modusabhaengige Laden von `.codex/AGENTS.md` und `.claude/CLAUDE.md` in den Prompt-Kontext eingebracht werden? | blocking | human |

## Next Step

In `M6 Apply` den verbindlichen Initialisierungs-Trigger, die Konfliktstrategie und den Coder-spezifischen Prompt-Kontext fuer `AGENTS.md`/`CLAUDE.md` festlegen.
