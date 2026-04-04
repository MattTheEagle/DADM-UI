artifact: monitor-output
milestone: M7
phase: MONITOR
status: complete
date: 2026-04-01

## input_summary

- Deploy-Artefakt: [M7-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M7-deploy-output.md)
- Gepruefte Implementierung:
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)

## validation_result

- Ergebnis: M7-Ziele sind erreicht, der Event-Vertrag ist explizit und technisch abgesichert.
- Befund: keine offenen `medium+` Findings fuer M7-Abschluss.
- AC-Status:
  - AC-M7-01: erfuellt
  - AC-M7-02: erfuellt
  - AC-M7-03: erfuellt
  - AC-M7-04: erfuellt
  - AC-M7-05: erfuellt

## evidence_summary

- Vertragsmodell:
  - `WorkflowEvent` enthaelt `USER_MESSAGE_SUBMITTED`, `MILESTONE_PLAN_SAVED`, `PHASE_CHANGED`.
  - `send(event, payload)` validiert Event-spezifische Payloads.
- Idempotenz und Guards:
  - Duplicate-Guard aktiv fuer `PHASE_OUTPUT_APPROVED` und `HUMAN_DECISION_SUBMITTED`.
  - Monitor-Check: zweites identisches `HUMAN_DECISION_SUBMITTED` wird verworfen (`False`).
- Workflow-Trigger:
  - `PHASE_CHANGED` wird bei Phasenwechsel erzeugt und an Prompt-Start uebergeben.
  - `MILESTONE_PLAN_SAVED` wird nach Planpersistenz gesendet.
- Prompt-Determinismus:
  - `build_prompt(..., trigger={...})` enthaelt in allen relevanten Phasen den Block `# Workflow Trigger`.
- Technische Integritaet:
  - `python3 -m py_compile src/state_machine.py src/ui/main_window.py src/bridge/prompt_builder.py` (ok)

## residual_findings

| # | Finding | Severity | Blocking |
|---|---|---|---|
| F1 | Kein interaktiver Qt-UI-Endtest (echte Klickfolge in laufender GUI) im Monitor ausgefuehrt; Absicherung basiert auf Sequenztests + Codepfadnachweis. | low | no |

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M7-discover-output.md` | immutable |
| apply-output | `docs/decisions/M7-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M7-deploy-output.md` | immutable |
| monitor-output | `docs/decisions/M7-monitor-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Event-Vertrag ist nun strikt; externe/alte Call-Sites ohne Payload muessen angepasst werden, falls zukuenftig weitere Aufrufer hinzukommen. | low |
| R2 | Trigger-Block vergroessert Promptlaenge und kann bei sehr grossem Kontext das Tokenbudget belasten. | low |

## recommendation

start_next_milestone

## next_step

M8 Discover starten, um den Review-Modus-Freigabefluss (`Output bestaetigen` pro Phase, Monitor-Endoptionen) auf Vertragskonformitaet und UI-Guards zu pruefen.
