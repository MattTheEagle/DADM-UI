artifact: discover-output
milestone: M1
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- [ui-plan.md](/home/matt/Coding/DADM-UI/context/ui-plan.md)
- [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md) (enthaelt Plan V3, M1 Scan-Auftrag)
- Quellcode-Inventar unter `src/` mit Fokus auf:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
  - [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
  - Screens unter `src/ui/screens/`
  - Runner unter `src/bridge/`
- Projektabhangigkeiten aus [requirements.txt](/home/matt/Coding/DADM-UI/requirements.txt)

## Current-State Summary

- Relevant:
  - Es existiert ein funktionsfaehiger Grundfluss mit Start -> Modus -> Setup -> Milestones -> Working/Doku.
  - State Machine unterstuetzt die Kernzustaende inkl. `AWAITING_HUMAN`.
  - Prompt Builder laedt BIOS-Karten profil- und phasenabhaengig.
  - Doku-Ansicht als 2x2-Quadranten (`DISCOVER`, `APPLY`, `DEPLOY`, `MONITOR`) ist vorhanden.
  - Analyse-Panel und Zeit-/Tokenmetriken sind bereits in der Working-Ansicht implementiert.
- Relevant, aber abweichend von Ziel:
  - Work-Mode nutzt intern `Analyze` statt gewuenschtem `Analyse`.
  - Header-Titel der Working-Ansicht heisst `Working`, nicht `Aktuelle Phase`.
  - Setup-Kopie kopiert aktuell nur `.dadm-main-framework`, nicht `.codex` und `.claude/CLAUDE.md`.
  - Prompt Builder erwartet bei `SETUP` weiterhin `AI_BIOS.md`, was im Zielablauf explizit als Setup-Start behandelt werden soll.
- Nicht relevant fuer M1-Entscheidung:
  - Historische/geloschte Artefakte ausserhalb des laufenden UI-Flows.
- Unclear:
  - Ob alle bestehenden `.pyc`-Dateien absichtlich versioniert sind oder Build-Artefakte darstellen.
  - Ob alte entfernte Screen-Module (`phase_screen`, `projektbrief_screen`, `boundaries_screen`) final ersetzt sind.

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | App Entry | Qt-Startpunkt der App | `src/main.py` | present |
| I2 | Window Orchestrator | Screen-Wechsel, Runner, State-Machine-Anbindung | `src/ui/main_window.py` | present |
| I3 | State Machine | Workflow-Zustaende und Event-Transitionen | `src/state_machine.py` | present |
| I4 | Prompt Builder | Profil-/Phasenbasierte Prompt-Konstruktion | `src/bridge/prompt_builder.py` | present |
| I5 | Claude Runner | CLI-Ausfuehrung via `claude` | `src/bridge/cli_runner.py` | present |
| I6 | Codex Runner | CLI-Ausfuehrung via `codex exec` | `src/bridge/codex_runner.py` | present |
| I7 | Start Screen | Pfadauswahl + `Starte Projekt` Guard | `src/ui/screens/start_screen.py` | present |
| I8 | Modus Screen | Profil/Coder/Arbeitsmodus-Auswahl | `src/ui/screens/modus_screen.py` | present |
| I9 | Setup Screen | Setup-Konversation + `Beende Workflow` | `src/ui/screens/setup_screen.py` | present |
| I10 | Milestones Screen | Plan-Generierung/Freigabe | `src/ui/screens/milestones_screen.py` | present |
| I11 | Working Screen | Laufende Phase, Output/Input, Doku/Abort | `src/ui/screens/auto_run_screen.py` | present |
| I12 | Doku Screen | 4-Quadranten-Phasenoutput-Anzeige | `src/ui/screens/doku_screen.py` | present |
| I13 | Styles | Zentrale Button/Header/Separator Styles | `src/ui/styles.py` | present |
| I14 | Setup Context | Boundaries/Scope Input-Dateien | `context/setup/*` | present |
| I15 | Decision Store | Aktiver Milestone-Plan V3 | `docs/decisions/MILESTONE_PLAN_V2.md` | present |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | Python | unknown | present |
| D2 | PySide6 | `>=6.5.0` | present |
| D3 | Claude CLI (`claude`) | unknown | unclear |
| D4 | Codex CLI (`codex`) | unknown | unclear |
| D5 | Lokale Runtime `.dadm-main-framework` | snapshot vorhanden | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Work-Mode-Bezeichner `Analyze` weicht von gefordertem `Analyse` ab und kann UI/Event-Abgleich brechen. | `medium` | yes |
| R2 | Setup kopiert nur `.dadm-main-framework`; geforderte Uebernahme von `.codex` und `.claude/CLAUDE.md` fehlt. | `high` | yes |
| R3 | Viele `.pyc`- und geloeschte Altmodule im Worktree erschweren klare Klassifizierung ohne Bereinigungsregel. | `medium` | yes |
| R4 | Human-Decision-Trigger basiert auf Textmatching im Output, dadurch potenziell fragil. | `medium` | no |
| R5 | State-Label wird bereits angezeigt; nur UI-Position/Benennung kann noch abweichen. | `low` | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Sollen `.pyc`-Dateien und alte geloeschte Module fuer M1 explizit als `loeschen` markiert und aus VCS ausgeschlossen werden? | blocking | human |
| Q2 | Soll `MILESTONE_PLAN_V2.md` in `MILESTONE_PLAN_V3.md` umbenannt werden (Dateiname vs. Header-Version)? | important | human |
| Q3 | Soll `Dokumentation` als Button-Label den Text `Zeige Doku` vollstaendig ersetzen oder nur im jeweiligen Screen-Kontext? | important | human |

## M1 Scan-Klassifizierung (weiterverwenden / umschreiben / loeschen)

| # | Pfad/Modul | Entscheidung | Begruendung | Risiko |
|---|---|---|---|---|
| C1 | `src/state_machine.py` | weiterverwenden | Kern-Transitions inkl. Human-Decision bereits vorhanden und passend zur Ziellogik. | low |
| C2 | `src/ui/screens/start_screen.py` | weiterverwenden | Pfadauswahl und Start-Guard bereits implementiert; Text nur fein zu validieren. | low |
| C3 | `src/ui/screens/setup_screen.py` | weiterverwenden | Enthaltener Setup-Flow passt strukturell (grosses Output, kleines Input, Senden). | low |
| C4 | `src/ui/screens/doku_screen.py` | weiterverwenden | 2x2-Phasenlayout entspricht Zielvorgabe. | low |
| C5 | `src/bridge/cli_runner.py` | weiterverwenden | Solide Prozesskapselung fuer CLI-Ausgabe/Fehlerhandling. | low |
| C6 | `src/bridge/codex_runner.py` | weiterverwenden | Coder-Umschaltung Codex/Claude bereits adressiert. | low |
| C7 | `src/ui/screens/modus_screen.py` | umschreiben | `Analyze` muss auf `Analyse` harmonisiert werden (UI + interne Werte). | medium |
| C8 | `src/ui/main_window.py` | umschreiben | Setup-Kopie, Event-Guarding und einige Label/Flows weichen von Zielbild ab. | high |
| C9 | `src/bridge/prompt_builder.py` | umschreiben | Setup-/Phase-Trigger und Milestone-Plan-Erkennung muessen praezisiert werden. | medium |
| C10 | `src/ui/screens/auto_run_screen.py` | umschreiben | Header/Buttons teilweise anders benannt; Review/Analyse-Feinregeln nachzuschaerfen. | medium |
| C11 | `src/ui/styles.py` | umschreiben | Optional fuer konsistente Terminologie/visuelle Anpassungen notwendig. | low |
| C12 | `src/ui/screens/boundaries_screen.py` (deleted) | loeschen | Altes Screen-Konzept, im aktuellen Flow nicht mehr verwendet. | low |
| C13 | `src/ui/screens/projektbrief_screen.py` (deleted) | loeschen | Durch Setup-Screen ersetzt. | low |
| C14 | `src/ui/screens/phase_screen.py` (deleted) | loeschen | Durch `auto_run_screen.py` ersetzt. | low |
| C15 | `src/**/__pycache__/*.pyc` | loeschen | Build-Artefakte, nicht Teil funktionaler Zielarchitektur. | medium |

## Next Step

In `APPLY` zuerst die verbindlichen Umschreibungsgrenzen fuer `main_window.py`, `prompt_builder.py`, `modus_screen.py` und `auto_run_screen.py` festlegen und die Loeschregeln fuer Altmodule/`__pycache__` entscheiden.
