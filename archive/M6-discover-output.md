artifact: discover-output
milestone: M6
phase: DISCOVER
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/MILESTONE_PLAN_V2.md` §M6 (goal, scope, constraints, AC)
- `docs/decisions/M5-deploy-output.md` (M5 abgeschlossen, carry-forward R1)
- `src/bridge/cli_runner.py` (vollständig gelesen)
- `src/bridge/prompt_builder.py` (vollständig gelesen)
- `src/ui/main_window.py` (vollständig gelesen)
- `src/ui/screens/phase_screen.py` (vollständig gelesen)
- `.dadm-main-framework/framework/templates/discover-output.md`
- `.dadm-main-framework/framework/templates/apply-output.md`
- `.dadm-main-framework/framework/core/phases.md`
- `claude --help` (CLI-Syntax verifiziert)
- `context/setup/scope.md`, `context/setup/boundaries.md`

---

## Current-State Summary

| Item | Status |
|---|---|
| `src/bridge/prompt_builder.py` | vorhanden — DISCOVER/APPLY/DEPLOY/MONITOR-Handler implementiert |
| `src/bridge/cli_runner.py` | vorhanden — **falsche CLI-Aufruf-Syntax** (siehe R1) |
| Phase-Output auf Disk schreiben | fehlt — kein File-I/O nach CLI-Lauf |
| `_phase_data` Datei-Laden (M4-R1) | fehlt — immer noch in-memory only |
| Doku-Screen aus Dateien laden | fehlt — liest nur `_phase_data` (in-memory) |
| Framework-Templates vorhanden | `.dadm-main-framework/framework/templates/` — `discover-output.md`, `apply-output.md` vorhanden |
| Framework-Prompts vorhanden | `.dadm-main-framework/framework/prompts/bootstrap-prompts.md` — vorhanden |
| `claude --help` | `-p` / `--print` = non-interactive print mode; Prompt ist positionales Argument |

---

## Inventory

| # | Name | Beschreibung | Ort | Status |
|---|---|---|---|---|
| I1 | `prompt_builder.build_prompt()` | Baut phasenspezifischen Prompt aus context/-Dateien und Framework-Templates | `src/bridge/prompt_builder.py:10` | vorhanden, funktionsfähig |
| I2 | `CliRunner.start()` | Startet `claude` als QProcess | `src/bridge/cli_runner.py:19` | vorhanden, **Aufruf-Bug** |
| I3 | `PhaseScreen.append_output()` | Hängt Zeile an Output-Area an | `src/ui/screens/phase_screen.py:204` | vorhanden |
| I4 | `MainWindow._on_run_requested()` | Verbindet CliRunner mit PhaseScreen, übergibt Prompt | `src/ui/main_window.py:379` | vorhanden |
| I5 | `MainWindow._phase_data` | In-memory dict für Phase-I/O | `src/ui/main_window.py:124` | vorhanden, kein Datei-I/O |
| I6 | `DokuScreen.set_phase_data()` | Befüllt Doku-Screen aus `_phase_data` | `src/ui/screens/doku_screen.py` | vorhanden |
| I7 | `docs/decisions/` | Zielverzeichnis für Phase-Output-Dateien | `docs/decisions/` | vorhanden |
| I8 | discover-output.md Template | Framework-Template für Discover-Output | `.dadm-main-framework/framework/templates/discover-output.md` | vorhanden |
| I9 | apply-output.md Template | Framework-Template für Apply-Output | `.dadm-main-framework/framework/templates/apply-output.md` | vorhanden |

---

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | `claude` CLI | 2.1.83 (Claude Code) | present — `/home/matt/.local/bin/claude` |
| D2 | PySide6 | 6.10.2 | present |
| D3 | Python | 3.14 | present |

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | **CLI-Aufruf-Syntax falsch**: `cli_runner.py` startet `claude -p --message <msg>` — `--message` ist kein gültiges Flag. Korrekt: `claude -p "<prompt>"` (Prompt als positionales Argument). Aktuell schlägt jeder CLI-Start fehl. | high | ja |
| R2 | Phase-Output wird nicht auf Disk geschrieben: nach `finished` Signal wird kein Artefakt in `docs/decisions/` erzeugt. Folge-Phasen (APPLY liest Discover-Output) lesen leere Dateien. | high | ja |
| R3 | `_phase_data` bleibt in-memory: Doku-Screen zeigt nach App-Neustart nichts. Niedriger Impact für M6 (kein Neustart im Workflow), aber Designlücke. | low | nein |
| R4 | Prompt-Länge: DEPLOY-Prompt enthält Apply-Output vollständig — bei großen Outputs ggf. zu lang. | low | nein |
| R5 | `prompt_builder` liest `.dadm-main-framework/` — falls Projektordner ≠ DADM-UI, ist `.dadm-main-framework/` nicht vorhanden. Für diesen Milestone wird DADM-UI als eigener Projektordner verwendet. | info | nein |

---

## Open Questions

| # | Frage | Priorität | Owner |
|---|---|---|---|
| Q1 | Soll der CLI-Output auch in `_phase_data` (in-memory) gespeichert werden, oder nur auf Disk? | important | User |
| Q2 | Soll die Output-Datei kontinuierlich während des Laufs geschrieben werden (streaming), oder erst nach `finished`? | important | agent → Apply |
| Q3 | Dateiname-Schema für Phase-Outputs: M5 nutzte `M5-discover-output.md`, `prompt_builder` erwartet `{milestone_id}-discover-output.md` — ist das konsistent mit dem Schema in `docs/decisions/`? | important | agent |

**Antwort Q3 (aus Bestandsaufnahme):** `M5-discover-output.md` und `prompt_builder.py`-Leselogik (`f"{milestone_id}-discover-output.md"`) sind konsistent. Schema: `{MX}-{phase_lower}-output.md`. Gilt als geklärt.

---

## Next Step

Apply: R1 (CLI-Syntax-Bug) und R2 (Output-Datei-Schreiben) beheben — Architektur für korrekten `cli_runner`-Aufruf und Output-Persistenz nach Laufende definieren.
