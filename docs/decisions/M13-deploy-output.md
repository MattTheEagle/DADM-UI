artifact: deploy-output
milestone: M13
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M13-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M13-apply-output.md)
- Umzusetzende Findings: F1 bis F5

## implementation_summary

- F1 (Setup-Fehlerpfad) behoben:
  - `_on_setup_runner_finished(exit_code)` wertet Exit-Code aus.
  - Bei Fehler wird Confirm explizit deaktiviert und Fehlhinweis im Setup-Output angezeigt.
  - Bei Erfolg wird Confirm wie bisher aktiviert.
- F2 (Dead Code) bereinigt:
  - `_pre_doku_screen` entfernt (Feld + Zuweisung in Doku-Request).
- F3 (Token-Semantik) geklaert:
  - Metrik intern auf `tokens_latest` umgestellt.
  - Analyse-UI labelt als `Tokens (letzter Stand)`.
  - Analyse-Ausgabe und Report-Text auf Snapshot-Semantik angepasst.
- F4 (Doppelcode Runner-Start) reduziert:
  - Gemeinsamer Helper `_start_ai_run(prompt, phase_name)` eingefuehrt.
  - `_start_phase` und `_start_rework` verwenden den Helper.
- F5 (StateMachine-Interna) entkoppelt:
  - Read-only Property `has_more_milestones` in `StateMachine`.
  - MainWindow nutzt Property statt privatem Feldzugriff.

## files_changed

- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [setup_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/setup_screen.py)
- [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
- [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
- [M13-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M13-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/ui/main_window.py src/ui/screens/setup_screen.py src/ui/screens/auto_run_screen.py src/state_machine.py src/bridge/prompt_builder.py` (ok)
- Pfadtest (offscreen Qt):
  - Setup failure: `confirm_after_fail=False`
  - Setup success: `confirm_after_ok=True`
  - Token parse: `tokens_latest=1234`
  - StateMachine property: `has_more_prop=True`
- Grep-Nachweis:
  - keine verbliebenen Treffer fuer:
    - `_pre_doku_screen`
    - `_sm._has_more_milestones`
    - `Token-Verbrauch seit Start`
    - `Tokens (AI)`

## acceptance_checklist

- [x] AC-M13-01: F1 behoben (Setup-Confirm nicht mehr bei Runner-Fehler aktivierbar).
- [x] AC-M13-02: F2 bereinigt (Dead Code entfernt).
- [x] AC-M13-03: F3 semantisch klar (Token-Snapshot statt implizitem Gesamtverbrauch).
- [x] AC-M13-04: F4 umgesetzt (Runner-Doppelcode reduziert).
- [x] AC-M13-05: F5 umgesetzt (StateMachine-Interna entkoppelt).

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Tokenmetrik bleibt vom CLI-Output-Format abhaengig; Semantik ist nun klar, Quelle weiterhin extern. | low |
| R2 | Runner-Refactor wurde verhaltensgleich umgesetzt; tiefer E2E-Lauf mit realen CLIs steht noch aus. | low |

## next_step

`M13 monitor` starten.
