artifact: deploy-output
milestone: M7
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M7-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M7-apply-output.md)
- Ziel: Event-Vertrag produktiv verifizieren (State Machine + MainWindow-Verdrahtung + Prompt-Trigger)

## deployment_summary

- Event-Vertrag ist aktiv im Laufzeitpfad:
  - `USER_MESSAGE_SUBMITTED` wird fuer Setup- und Workflow-Senden gesendet.
  - `MILESTONE_PLAN_SAVED` wird nach Speichern von `milestone-plan.md` gesendet.
  - `PHASE_CHANGED` wird bei jedem Phasenwechsel gesendet und als Trigger an den Prompt Builder durchgereicht.
- Zentrale Guard-Mechanik ist aktiv:
  - Payload-Validierung in `StateMachine.send(event, payload)`.
  - Idempotenz-Guard fuer `PHASE_OUTPUT_APPROVED` und `HUMAN_DECISION_SUBMITTED`.
- Prompt Builder verarbeitet Trigger in allen relevanten Phasen:
  - Setup, Plan, Discover, Apply, Deploy, Monitor, Rework.

## files_validated

- [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
- [M7-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M7-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/state_machine.py src/ui/main_window.py src/bridge/prompt_builder.py` (ok)
- End-to-End State-Machine-Sequenztest:
  - Erfolgreich durchlaufen: `SETUP -> PLAN_REVIEW -> DISCOVER -> APPLY -> AWAITING_HUMAN -> APPLY -> DEPLOY -> MONITOR -> COMPLETED`.
  - Nachweis: `HUMAN_DECISION_SUBMITTED` fuehrt korrekt von `AWAITING_HUMAN` zur Rueckkehrphase.
  - Nachweis: falscher/duplizierter `PHASE_OUTPUT_APPROVED` wird verworfen.
- Prompt-Trigger-Verifikation:
  - `build_prompt(..., trigger={...})` enthaelt `# Workflow Trigger` fuer `SETUP`, `PLAN`, `DISCOVER`, `APPLY`, `DEPLOY`, `MONITOR`, `DISCOVER_REWORK`.
- Verdrahtungsnachweis:
  - `rg` bestaetigt Nutzung von `WorkflowEvent.USER_MESSAGE_SUBMITTED`, `WorkflowEvent.MILESTONE_PLAN_SAVED`, `WorkflowEvent.PHASE_CHANGED` in MainWindow + StateMachine.

## acceptance_checklist

- [x] AC-M7-01: `Senden` ist als fachliches Event im Produktivpfad aktiv.
- [x] AC-M7-02: `HUMAN_DECISION_SUBMITTED` wird mit strukturiertem Payload verarbeitet.
- [x] AC-M7-03: Idempotenz- und Payload-Guards greifen in der zentralen State Machine.
- [x] AC-M7-04: `MILESTONE_PLAN_SAVED` und `PHASE_CHANGED` sind explizite Trigger im Workflow.
- [x] AC-M7-05: Prompt Builder verarbeitet Trigger deterministisch in allen relevanten Phasen.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Kein GUI-klickbasierter Volltest mit echter Qt-Session ausgefuehrt; Deploy basiert auf technischen Sequenztests und Verdrahtungsnachweisen. | low |
| R2 | Trigger-Block vergroessert Prompt-Kontext; bei sehr langen Projektkontexten kann Token-Budget beeinflusst werden. | low |

## next_step

M7 Monitor starten: manueller UI-Durchlauf (Review + Auto-Run) mit Fokus auf Doppelklick-Szenarien, HD-Rueckkehrpfad und sichtbare Fehlermeldungen bei verworfenen Events.
