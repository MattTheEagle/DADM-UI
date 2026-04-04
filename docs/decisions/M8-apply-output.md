artifact: apply-output
milestone: M8
phase: APPLY
status: complete
date: 2026-04-01

## input_summary

- Discover-Artefakt: [M8-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M8-discover-output.md)
- Human-Entscheidungen:
  - Q1: Monitor-`Naechsten Milestone starten` intern als `Output bestaetigen` vereinheitlichen -> ja
  - Q2: Review-Guard zusaetzlich zentral in State Machine -> ja
  - Q3: Explizites Freigabe-Artefakt pro Phase -> ja

## implementation_summary

- Review-Guard zentralisiert (State Machine):
  - `StateMachine` erhaelt `set_work_mode(...)`.
  - `PHASE_OUTPUT_APPROVED`-Payload verlangt jetzt `approved_by_human` (bool) und `approval_action` (string).
  - In `Review` wird `PHASE_OUTPUT_APPROVED` nur akzeptiert, wenn `approved_by_human == True`.
- Freigabe-Events vereinheitlicht:
  - Alle Freigaben laufen ueber `_send_phase_output_approved(...)` mit explizitem Payload.
  - Auto-Advance nutzt dasselbe Event mit `approved_by_human=False` und Action `auto_advance`/`auto_complete`.
  - Monitor-`Naechsten Milestone starten` nutzt denselben Freigabeweg mit Action `next_milestone`.
- Monitor-Endoptionen (Review) erweitert:
  - In `MONITOR` sind jetzt beide Optionen sichtbar: `Workflow abschließen` und (bei weiteren Milestones) `Nächsten Milestone starten`.
  - Bei explizitem `Workflow abschließen` trotz weiterer Milestones wird `has_more_milestones` vor Abschluss auf `False` gesetzt.
- Freigabe-Artefakt je Phase:
  - Neue Persistenz `docs/decisions/review-approval-{milestone}-{phase}.md`.
  - Wird bei menschlicher Freigabe geschrieben (inkl. Action, State, Output-Referenz).

## files_changed

- [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
- [M8-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M8-apply-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/state_machine.py src/ui/main_window.py src/ui/screens/auto_run_screen.py src/bridge/prompt_builder.py` (ok)
- Review-Guard Runtime-Test:
  - In `Review`: `PHASE_OUTPUT_APPROVED` mit `approved_by_human=False` -> `False`.
  - In `Review`: `PHASE_OUTPUT_APPROVED` mit `approved_by_human=True` -> `True`.
  - In `Auto Run`: `PHASE_OUTPUT_APPROVED` mit `approved_by_human=False` -> `True`.
- Verdrahtungsnachweis:
  - `rg` zeigt neue Felder `approved_by_human`, `approval_action` in MainWindow + StateMachine.
  - `rg` zeigt Review-Artefaktpfad `review-approval-{milestone}-{phase}.md`.

## acceptance_checklist

- [x] AC-M8-01: Ohne menschliche Freigabe kein Phasenwechsel im Review-Modus.
- [x] AC-M8-02: `Output bestaetigen` bleibt der zentrale Freigabemechanismus je Phase.
- [x] AC-M8-03: Monitor bietet in Review die Endoptionen `naechster Milestone` und `Projektende`.
- [x] AC-M8-04: Review-Freigaben werden als eigene Artefakte dokumentiert.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Review-Guard ist mode-abhaengig; falls neue Work-Modes eingefuehrt werden, muss `set_work_mode(...)` konsistent gesetzt werden. | low |
| R2 | Bei `Workflow abschließen` trotz verbleibender Milestones wird bewusst ein frueher Projektabschluss erzwungen. | low |

## next_step

M8 Deploy: End-to-End-Verifikation des Review-Flows (Discover->Apply->Deploy->Monitor) mit beiden Monitor-Endoptionen und Nachweis der `review-approval-*` Artefakte.
