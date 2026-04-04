artifact: apply-output
milestone: M7
phase: APPLY
status: complete
date: 2026-04-01

## input_summary

- Discover-Artefakt: [M7-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M7-discover-output.md)
- Human-Entscheidung: "folge ueberall deinen empfehlungen"
- Umgesetzte Empfehlungen:
  - `Senden` als fachliches Event (`USER_MESSAGE_SUBMITTED`)
  - Payload-Schema fuer kritische Events
  - Idempotenz zentral in State Machine
  - Explizite Trigger `MILESTONE_PLAN_SAVED` und `PHASE_CHANGED` aus Workflow-Ebene in Prompt Builder

## implementation_summary

- State-Machine-Vertrag erweitert:
  - Neue Events: `USER_MESSAGE_SUBMITTED`, `MILESTONE_PLAN_SAVED`, `PHASE_CHANGED`.
  - `send(event, payload)` mit Payload-Validierung.
  - Idempotenz-Guard zentral fuer `PHASE_OUTPUT_APPROVED` und `HUMAN_DECISION_SUBMITTED`.
  - `PHASE_OUTPUT_APPROVED` verlangt Payload-Phase == aktuellem State.
- MainWindow auf Vertragsnutzung umgestellt:
  - Setup- und Workflow-`Senden` feuern `USER_MESSAGE_SUBMITTED` mit Payload.
  - `PHASE_OUTPUT_APPROVED` laeuft zentral ueber `_send_phase_output_approved(...)` mit validiertem Payload.
  - `HUMAN_DECISION_SUBMITTED` wird mit strukturiertem Payload gesendet.
  - Nach Plan-Speicherung wird `MILESTONE_PLAN_SAVED` gesendet.
  - Bei jedem Phasenwechsel wird `PHASE_CHANGED` gesendet und als Trigger an `_start_phase(...)` uebergeben.
- Prompt Builder Trigger-Kontext explizit gemacht:
  - Neuer `# Workflow Trigger`-Block via `trigger`-Argument.
  - Block wird in Setup-, Plan-, Phase- und Rework-Prompts eingebettet.

## files_changed

- [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
- [M7-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M7-apply-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/state_machine.py src/ui/main_window.py src/bridge/prompt_builder.py` (ok)
- State-Machine-Laufzeitcheck:
  - `USER_MESSAGE_SUBMITTED` bleibt im aktuellen State (non-transition contract event).
  - `PHASE_OUTPUT_APPROVED` mit falscher `phase` wird verworfen.
  - Doppelte `PHASE_OUTPUT_APPROVED`-Payload im selben State wird verworfen.
- Prompt-Trigger-Check:
  - `build_prompt(..., trigger={...})` enthaelt `# Workflow Trigger` inkl. `name: PHASE_CHANGED`.

## acceptance_checklist

- [x] AC-M7-01: `Senden` ist als fachliches Event modelliert.
- [x] AC-M7-02: `HUMAN_DECISION_SUBMITTED` nutzt ein strukturiertes Payload-Schema.
- [x] AC-M7-03: Idempotenz-Schutz ist zentral in der State Machine implementiert.
- [x] AC-M7-04: `Milestone-Plan gespeichert` und `Phase gewechselt` werden explizit als Trigger modelliert.
- [x] AC-M7-05: Prompt Builder verarbeitet Trigger deterministisch.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | `USER_MESSAGE_SUBMITTED` ist aktuell non-transitional; falls spaeter Side-Effects daran geknuepft werden, braucht es klare Reihenfolge-Regeln. | low |
| R2 | Trigger-Block wird fuer alle Phase- und Setup-Prompts eingebettet; bei sehr langen Kontexten kann Prompt-Laenge steigen. | low |

## next_step

M7 Deploy: End-to-End-Flow gegen UI-Ereignisse pruefen (Review und Auto-Run), insbesondere doppelte Button-Klicks und HD-Rueckkehrpfad.
