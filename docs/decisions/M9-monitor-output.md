artifact: monitor-output
milestone: M9
phase: MONITOR
status: complete
date: 2026-04-01

## input_summary

- Deploy-Artefakt: [M9-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M9-deploy-output.md)
- Gepruefte Dateien:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)

## validation_result

- Ergebnis: M9-Ziele fuer Auto-Run/Analyse-Durchlaufsteuerung sind umgesetzt.
- Befund: keine offenen `medium+` Findings fuer M9-Abschluss.
- AC-Status:
  - AC-M9-01: erfuellt
  - AC-M9-02: erfuellt
  - AC-M9-03: erfuellt
  - AC-M9-04: erfuellt

## evidence_summary

- HD-Stop robustifiziert:
  - `EVENT:HUMAN_DECISION_REQUIRED` wird erkannt; optionales `EVENT_DATA` JSON wird geparst.
  - Legacy-Fallback auf bestehende String-Patterns bleibt aktiv.
- Race-Condition-Schutz:
  - `run_id` wird pro Phasen-/Rework-Run vergeben.
  - `_on_runner_finished` ignoriert stale callbacks mit nicht aktiver `run_id`.
- Auto/Analyse Submit-Verhalten:
  - Submit ist standardmaessig deaktiviert.
  - Submit wird nur bei `AWAITING_HUMAN` aktiviert.
- Prompt-Vertrag:
  - Marker-Anweisung fuer Human Decision in DISCOVER/APPLY/DEPLOY/MONITOR/REWORK integriert.
- Technischer Nachweis:
  - `python3 -m py_compile src/ui/main_window.py src/ui/screens/auto_run_screen.py src/bridge/prompt_builder.py src/state_machine.py` (ok)

## residual_findings

| # | Finding | Severity | Blocking |
|---|---|---|---|
| F1 | Legacy-Fallback bleibt aktiv und erhaelt temporaer zwei HD-Erkennungspfade. | low | no |
| F2 | Kein kompletter End-to-End-Live-Run mit echtem CLI-Agent-Ausgabeprotokoll im Monitor ausgefuehrt; Verifikation erfolgte ueber gezielte Funktions-/Screen-Tests. | low | no |

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M9-discover-output.md` | immutable |
| apply-output | `docs/decisions/M9-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M9-deploy-output.md` | immutable |
| monitor-output | `docs/decisions/M9-monitor-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Marker-Vertrag setzt voraus, dass die verwendeten Modelle den Output-Vertrag einhalten. | medium |
| R2 | Ohne vollstaendigen Live-Run bleibt ein Restrisiko fuer seltene Integrationszeitpunkte zwischen Runner und UI bestehen. | low |

## recommendation

start_next_milestone

## next_step

M10 Discover starten, um den `Aktuelle Phase` Screen gegen den aktualisierten Event-/Runner-Vertrag und die Statusanzeige konsistent zu pruefen.
