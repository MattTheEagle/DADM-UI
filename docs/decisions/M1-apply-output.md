artifact: apply-output
milestone: M1
phase: APPLY
status: complete
date: 2026-04-01

## Input Summary

- Geschlossener Discover-Output: [M1-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M1-discover-output.md)
- Zielvorgaben: [ui-plan.md](/home/matt/Coding/DADM-UI/context/ui-plan.md)
- Aktiver Planstand: [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Geltende Randbedingungen:
  - Keine direkte UI<->KI-Kommunikation
  - UI und Framework klar trennen
  - Bestehendes UI-Design beibehalten

## Solution Design

### 1) Zielarchitektur fuer M1 (Klassifizierung operationalisieren)

- `weiterverwenden` (ohne Strukturumbau):
  - `src/state_machine.py`
  - `src/ui/screens/start_screen.py`
  - `src/ui/screens/setup_screen.py`
  - `src/ui/screens/doku_screen.py`
  - `src/bridge/cli_runner.py`
  - `src/bridge/codex_runner.py`
- `umschreiben` (gezielte Refactor- und Schnittstellenanpassung):
  - `src/ui/main_window.py`
  - `src/bridge/prompt_builder.py`
  - `src/ui/screens/modus_screen.py`
  - `src/ui/screens/auto_run_screen.py`
  - `src/ui/styles.py` (nur falls Label-/Style-Konvergenz erforderlich)
- `loeschen` (nicht mehr Teil der aktiven Architektur):
  - alte Screen-Module: `boundaries_screen.py`, `projektbrief_screen.py`, `phase_screen.py` (bereits entfernt)
  - Build-Artefakte unter `src/**/__pycache__/*.pyc`

### 2) Modulverantwortung nach Umschreibung

- `main_window.py`:
  - bleibt Orchestrator fuer Screen-Navigation, State-Machine-Events, Runner-Lifecycle
  - erhaelt klare Setup-Kopie-Pipeline:
    - kopiere `.dadm-main-framework`
    - kopiere `.codex`
    - kopiere `.claude/CLAUDE.md`
  - fuehrt zentralen Mode-Normalizer ein (`Analyze` -> `Analyse`) fuer Rueckwaertskompatibilitaet
- `prompt_builder.py`:
  - kapselt Setup-Trigger explizit in drei Kontexte:
    - Setup-Fragen
    - Milestone-Plan-Erstellung
    - Phasenprompts (Discover/Apply/Deploy/Monitor)
  - erkennt planrelevante Trigger deterministisch (Plan gespeichert, Phase gewechselt)
- `modus_screen.py`:
  - UI-Quelle fuer Work-Mode nur noch: `Review`, `Auto Run`, `Analyse`
  - Datenvertrag: `work_mode` ist kanonisch deutsch (`Analyse`)
- `auto_run_screen.py`:
  - Header-Titel auf `Aktuelle Phase`
  - Dokumentationsbutton-Label final konsistent (`Dokumentation` oder `Zeige Doku`, siehe TBD)
  - Review-spezifische Freigabeelemente bleiben erhalten, aber Event-Ausgabe strikt 1x pro Aktion

### 3) Event-Vertrag (Design, keine Implementierung)

- UI -> State Machine:
  - `PHASE_OUTPUT_APPROVED`: genau ein Dispatch je Klick
  - `HUMAN_DECISION_SUBMITTED`: nur aus `AWAITING_HUMAN`
  - `ABORT_WORKFLOW`: global von allen Nicht-Start-Screens
- UI -> Prompt Builder:
  - `USER_INPUT_SUBMITTED` (text + context phase)
  - `MILESTONE_PLAN_SAVED` (plan_path + milestone_count)
  - `PHASE_CHANGED` (old_phase, new_phase, milestone_id)
- Guard-Regeln:
  - idempotente Click-Guards im UI (Button temporaer disable bis Event quittiert)
  - state-basierte Annahmepruefung im MainWindow vor Dispatch

### 4) Dateisystem- und Loeschpolicy

- Setup-Copy Policy:
  - copy source from workspace root into selected project folder
  - `dirs_exist_ok=true` nur fuer freigegebene Zielpfade
  - Konfliktstrategie: existierende kritische Dateien niemals still ueberschreiben, stattdessen Fehlermeldung + Abbruch
- Deletion Policy:
  - Runtime darf keine Loeschungen in User-Projekten ohne explizite Aktion ausfuehren
  - Repo-Bereinigung (`__pycache__`, veraltete Module) erfolgt nur im Deploy-Schritt mit explizitem Scope

### 5) Workflow-Modell (M1-relevant)

- Start -> Modus -> Milestone Setup -> Aktuelle Phase -> Dokumentation
- `Beende Workflow` auf allen Nicht-Start-Screens
- State-Machine-Status bleibt global sichtbar in der Top-Bar
- Human-Decision bleibt als Gate erhalten:
  - trigger -> `AWAITING_HUMAN`
  - submit -> return to previous phase
  - reject/modify -> rework attempt, max 2

### 6) Deploy-Schnitt (Umsetzungsreihenfolge)

1. Work-Mode-Konvergenz (`Analyse`) in `modus_screen.py` + Normalizer in `main_window.py`.
2. Setup-Kopie-Pipeline in `main_window.py` auf `.codex` und `.claude/CLAUDE.md` erweitern.
3. `auto_run_screen.py` Labels und Header auf Zielbegriffe angleichen.
4. `prompt_builder.py` Trigger-Kontexte trennen und Phasenwechsel-/Plan-Speicher-Trigger formalisieren.
5. Cleanup-Commit fuer `__pycache__`/Altmodule gemaess freigegebener Loeschpolicy.

## Acceptance Criteria

AC-M1-01: Die Codebasis ist fuer M1 eindeutig in `weiterverwenden`/`umschreiben`/`loeschen` mit dateibezogener Umsetzungsreihenfolge spezifiziert.
AC-M1-02: Fuer jedes `umschreiben`-Modul sind Zielverantwortung und erwartete Schnittstellenverhalten beschrieben.
AC-M1-03: Der Event-Vertrag zwischen UI, State Machine und Prompt Builder ist mit Events und Guard-Regeln definiert.
AC-M1-04: Setup-Kopierverhalten umfasst `.dadm-main-framework`, `.codex` und `.claude/CLAUDE.md` inklusive Konfliktstrategie.
AC-M1-05: Loeschumfang und Loeschgrenzen (`__pycache__`, Altmodule) sind explizit dokumentiert und auf Deploy verschoben.

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Ungeklaerte Product-Entscheidung zum finalen Doku-Button-Label kann UI-Strings mehrfach aendern. | `medium` | yes |
| R2 | Ungeklaerte Repo-Policy zu `.pyc`-Tracking kann Cleanup-Deploy blockieren. | `medium` | yes |
| R3 | Konfliktstrategie fuer Setup-Kopie kann bestehende Nutzerordner betreffen und erfordert klare UX-Fehlerfaelle. | `high` | yes |
| R4 | Rueckwaertskompatibilitaet von `Analyze` zu `Analyse` kann Nebenpfade im Code uebersehen. | `medium` | no |

## Open TBDs

| # | TBD | Priority | Owner |
|---|---|---|---|
| T1 | Finale Entscheidung fuer Button-Terminologie: `Dokumentation` vs `Zeige Doku`. | blocking | human |
| T2 | Freigabe fuer Repo-Cleanup: `.pyc`-Dateien aus VCS entfernen und ignorieren. | blocking | human |
| T3 | Namenskonvergenz Plan-Datei: Datei auf `MILESTONE_PLAN_V3.md` umbenennen oder aktuellen Namen behalten. | important | human |

## Next Step

Im `DEPLOY` zuerst die Mode-Konvergenz und Setup-Kopie in `main_window.py`/`modus_screen.py` umsetzen, danach Event- und Label-Anpassungen in `prompt_builder.py` und `auto_run_screen.py`.
