artifact: discover-output
milestone: M5
phase: DISCOVER
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/M1-M4-summary.md` (M1–M4 abgeschlossen)
- `docs/decisions/MILESTONE_PLAN_V2.md` (draft, gerade erstellt)
- Vollständiger Quellcode `src/` (alle 14 Python-Dateien)
- `context/setup/scope.md`, `context/projectbrief.md`, `context/boundaries.md`
- `.dadm-main-framework/AI_CONTEXT.md`, `framework/core/phases.md`, `governance/guardrails.md`

---

## Current-State Summary

| Item | Status |
|---|---|
| `src/bridge/` | fehlt — neu anzulegen |
| `src/ui/screens/phase_screen.py` | vorhanden — Output-Area ist read-only QPlainTextEdit |
| `src/state_machine.py` | vollständig (9 States, 12 Events) |
| `src/ui/main_window.py` | vollständig — kein Prozess-Management |
| Claude Code CLI (`claude`) | Verfügbarkeit unbekannt — prüfen in Deploy |
| PySide6 QProcess | verfügbar (PySide6 6.10.2 installiert) |

---

## Inventory

| # | Name | Beschreibung | Ort | Status |
|---|---|---|---|---|
| I1 | QProcess API | Asynchroner Prozess-Start, readyReadStandardOutput Signal | PySide6.QtCore | verfügbar |
| I2 | PhaseScreen._output_view | QPlainTextEdit read-only, 140px | phase_screen.py:117 | vorhanden, erweiterbar |
| I3 | PhaseScreen._input_view | QPlainTextEdit read-only | phase_screen.py:98 | vorhanden |
| I4 | MainWindow._phase_data | dict {phase: (input, output)} — nur in-memory | main_window.py:122 | vorhanden, leer |
| I5 | ABORT_WORKFLOW Event | state_machine.py — setzt State zurück | state_machine.py:99 | vorhanden |
| I6 | `claude` CLI | `claude [prompt]` oder stdin | PATH — ungeprüft | unbekannt |

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | `claude` CLI ist im PATH des Nutzers — nicht verifiziert | medium | nein (prüfen in Deploy) |
| R2 | Claude Code CLI-Aufruf-Syntax für Prompt-Übergabe unbekannt (stdin vs. Flag) | medium | nein (recherchieren in Apply) |
| R3 | QProcess unter Wayland/Linux kann bei bestimmten Shells PATH-Probleme haben | low | nein |
| R4 | Output-Encoding: QProcess liefert QByteArray — explizite UTF-8-Dekodierung nötig | low | nein |

---

## Open Questions

1. Wie übergibt Claude Code CLI einen Prompt? (`--message`, `--prompt`, via stdin, oder Datei)?
2. Gibt es einen Non-Interactive-Mode für die CLI (kein TTY erforderlich)?
3. Kann `QProcess` den claude-Prozess bei ABORT sauber terminieren (SIGTERM)?

---

## Next Step

Apply: Architektur für `cli_runner.py` (QProcess-Wrapper) und Phase-Screen-Erweiterung
("Starte Claude" Button, live Output-Feed). Antworten auf OQ1–OQ3 aus Claude Code
Dokumentation / `claude --help` ableiten.
