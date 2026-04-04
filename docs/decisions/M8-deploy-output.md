artifact: deploy-output
milestone: M8
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M8-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M8-apply-output.md)
- Ziel: Review-Freigabefluss produktiv verifizieren (inkl. Monitor-Endoptionen)

## deployment_summary

- Review-Guard ist zentral aktiv:
  - `StateMachine` blockiert `PHASE_OUTPUT_APPROVED`, wenn `work_mode=Review` und `approved_by_human=False`.
- Freigabe-Event ist vereinheitlicht:
  - Alle Phasen (inkl. Monitor-Endoptionen) laufen ueber `PHASE_OUTPUT_APPROVED` mit Payload (`approved_by_human`, `approval_action`).
- Monitor-Endoptionen in Review sind umgesetzt:
  - `Workflow abschließen` und `Nächsten Milestone starten` sind sichtbar (zweite Option bei `has_more=true`).
  - Sequenztests bestaetigen: `complete_workflow -> COMPLETED`, `next_milestone -> DISCOVER`.
- Review-Artefakte sind integriert:
  - Bei menschlicher Freigabe wird `review-approval-{milestone}-{phase}.md` erzeugt.

## files_validated

- [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
- [M8-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M8-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/state_machine.py src/ui/main_window.py src/ui/screens/auto_run_screen.py src/bridge/prompt_builder.py` (ok)
- Review-Guard Test:
  - In Review: `approved_by_human=False` wird verworfen.
  - In Review: `approved_by_human=True` wird akzeptiert.
  - In Auto Run: `approved_by_human=False` wird akzeptiert.
- Monitor-Endoptionen Test:
  - `MONITOR + complete_workflow + has_more=false -> COMPLETED`
  - `MONITOR + next_milestone + has_more=true -> DISCOVER`
- Verdrahtungsnachweis:
  - `rg` zeigt Payload-Felder und Review-Artefaktpfad in MainWindow/StateMachine.

## acceptance_checklist

- [x] AC-M8-01: Ohne `Output bestaetigen` kein Phasenwechsel im Review-Modus.
- [x] AC-M8-02: `Output bestaetigen` ist zentraler Freigabepfad je Phase.
- [x] AC-M8-03: Monitor bietet beide Endoptionen (naechster Milestone / Projektende).
- [x] AC-M8-04: Review-Freigaben werden als Artefakte dokumentiert.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Kein interaktiver Qt-Klicktest im laufenden GUI-Prozess ausgefuehrt; Abnahme basiert auf Sequenztests + Codepfadnachweis. | low |
| R2 | `review-approval-*` Dateien werden aktuell pro Phase pro Milestone ueberschrieben (kein History-Suffix). | low |

## next_step

M8 Monitor starten: manueller UI-Durchlauf in Review-Modus mit realen Klickfolgen und Pruefung, dass `review-approval-*` pro Phase wie erwartet entsteht.
