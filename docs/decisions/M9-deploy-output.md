artifact: deploy-output
milestone: M9
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M9-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M9-apply-output.md)
- Umsetzungsziel:
  - R1: Strukturierter Human-Decision-Stop statt reinem String-Matching.
  - R2: `run_id`-Guard gegen spaete/duplizierte Runner-Callbacks.
  - R3 (optional): klares Submit-Verhalten in Auto/Analyse.

## implementation_summary

- R1 umgesetzt (strukturierter HD-Stop):
  - Neue Parserfunktion `_parse_human_decision_event(output)` in MainWindow.
  - Primärvertrag: `EVENT:HUMAN_DECISION_REQUIRED` + optional `EVENT_DATA: {...}` (JSON).
  - Legacy-Fallback auf bestehende Textmuster bleibt als Rueckwaertskompatibilitaet aktiv.
  - Prompt-Vertrag erweitert: DISCOVER/APPLY/DEPLOY/MONITOR/REWORK enthalten klare Marker-Anweisung.
- R2 umgesetzt (`run_id`-Guard):
  - Neue Variable `self._active_phase_run_id`.
  - Bei `_start_phase(...)` und `_start_rework(...)` wird je Lauf eine UUID gesetzt.
  - `finished`-Callback fuehrt `run_id` mit; `_on_runner_finished(...)` ignoriert stale callbacks.
  - `abort` loescht aktive Run-ID.
- R3 umgesetzt (Option A aus Apply):
  - Submit in Auto/Analyse standardmaessig deaktiviert.
  - Submit wird nur in `AWAITING_HUMAN` aktiviert.

## files_changed

- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
- [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
- [M9-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M9-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/ui/main_window.py src/ui/screens/auto_run_screen.py src/bridge/prompt_builder.py src/state_machine.py` (ok)
- HD-Parser Test:
  - Marker + `EVENT_DATA` wird erkannt (`marker_ok=True`, `payload_reason=risk`).
  - Legacy-Text wird weiterhin erkannt (Fallback aktiv).
- `run_id` stale callback Test:
  - Callback mit ungueltiger/alter `run_id` wird ignoriert und als stale geloggt.
- Verdrahtungsnachweis:
  - `rg` bestaetigt `run_id`-Closure in `_start_phase` und `_start_rework`.
  - `rg` bestaetigt `EVENT:HUMAN_DECISION_REQUIRED`-Vertrag im Prompt Builder.
  - `rg` bestaetigt Submit-Enable nur ueber `set_awaiting_human`-Pfad.

## acceptance_checklist

- [x] AC-M9-01: Auto/Analyse stoppt robust bei Human Decision.
- [x] AC-M9-02: Unerwuenschte Folge-Transition durch stale Runner-Callbacks wird verhindert.
- [x] AC-M9-03: Kein mehrfaches Triggern derselben Phase durch stale callbacks.
- [x] AC-M9-04: Review-Verhalten bleibt intakt (durch bestehenden Review-Guard in StateMachine).

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Legacy-Fallback fuer HD-Stop kann temporaer doppelte Erkennungspfade erhalten; mittelfristig sollte er entfernt werden. | low |
| R2 | Prompt-Marker-Vertrag wirkt nur, wenn der ausgefuehrte Agent den Vertrag beachtet. | medium |

## next_step

M9 Monitor: End-to-End-Monitoring des Auto-Run/Analyse-Flows mit Fokus auf HD-Stop-Marker im echten Runner-Output und Verifikation, dass stale callbacks keine Transition ausloesen.
