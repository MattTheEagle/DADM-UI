artifact: apply-output
milestone: M4
phase: APPLY
status: complete
date: 2026-03-26

---

## Input Summary

- `docs/decisions/M4-discover-output.md` (closed)
- R2 accepted: milestone-id = "M?" placeholder for now

---

## Solution Design

### DokuScreen(QWidget)

```
Layout (QVBoxLayout, no margins):
  header bar (56px, #181825):
    ["Doku"] title  [stretch]  ["Zurück zum Workflow" neutral button]
  body (QScrollArea):
    QVBoxLayout, 40px margins:
      for phase in [DISCOVER, APPLY, DEPLOY, MONITOR]:
        section header label (phase name, blue, bold)
        "Input" sublabel
        input_view: QPlainTextEdit read-only, 100px height
        "Output" sublabel
        output_view: QPlainTextEdit read-only, 100px height
        separator (except after last section)

Methods:
  set_phase_data(phase: str, input_text: str, output_text: str)
    fills the matching section's views

Signals:
  back_requested = Signal()
```

### HumanDecisionDialog(QDialog)

```
Layout (QVBoxLayout):
  "Artefakt" label
  artifact_view: QTextEdit read-only, 180px
  "Deine Entscheidung" label
  input_field: QTextEdit, 100px
  button row: [stretch] ["Sende Entscheidung" primary]

Signals:
  decision_submitted = Signal(str)   emits decision text

_on_send():
  if input_field non-empty: emit decision_submitted, accept()
```

### Main window additions

```
_pre_doku_screen: str        screen key active before "Zeige Doku" — for "Zurück"
_phase_data: dict[str, tuple[str,str]]   {phase_name: (input, output)}
_current_milestone_id: str   e.g. "M1" — incremented after each MONITOR complete
_current_phase: str          tracks active phase name for Human Decision filename

New/updated signal handlers:

  _on_doku_requested()         [already wired as lambda in M3 — replace]
    saves _pre_doku_screen = _current_screen
    updates doku_screen with current phase data
    _switch_screen("doku")

  _on_back_from_doku()
    _switch_screen(_pre_doku_screen)

  _on_human_decision_required()    [triggered by sm.send(HUMAN_DECISION_REQUIRED)]
    handled via state_changed → show HumanDecisionDialog
    pass last artifact text (placeholder for now)

  _on_human_decision_submitted(text: str)
    write docs/decisions/human-decision-{milestone_id}-{phase}.md
    sm.send(HUMAN_DECISION_SUBMITTED)

State tracking:
  On state_changed(old, new):
    update _current_phase when new in {DISCOVER, APPLY, DEPLOY, MONITOR}
  On AWAITING_HUMAN: open HumanDecisionDialog (non-blocking show, not exec)

File write — human decision:
  path: {project_path}/docs/decisions/human-decision-{milestone_id}-{phase}.md
  content: human-decision-record.md template with fields filled where known,
           decision field from user input
```

### Doku screen wiring fix

M3 wired "Zeige Doku" as `lambda: _switch_screen("doku")` — replace with
`_on_doku_requested()` to save pre-doku screen and refresh data.

---

## Acceptance Criteria

```
AC-M4-01: "Zeige Doku" from any phase screen switches to Doku; sidebar shows "doku".
AC-M4-02: "Zurück zum Workflow" returns to the screen that was active before Zeige Doku.
AC-M4-03: Doku screen is read-only (no editable fields).
AC-M4-04: Human Decision dialog opens when sm.send(HUMAN_DECISION_REQUIRED) fires.
AC-M4-05: "Sende Entscheidung" with non-empty input writes the decision file and fires
          HUMAN_DECISION_SUBMITTED; state returns to pre-AWAITING_HUMAN screen.
AC-M4-06: Human decision file path matches docs/decisions/human-decision-{id}-{phase}.md.
AC-M4-07: Full end-to-end cycle: Start → setup → Milestones → DISCOVER → APPLY →
          DEPLOY → MONITOR → completion — no traceback.
AC-M4-08: "Beende Workflow" resets all phase screens and returns to Start from
          any point in the workflow.
```

---

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | HumanDecisionDialog shown on AWAITING_HUMAN state_changed — dialog shown modally | low | no |
| R2 | Doku data sourced from _phase_data dict in main window — populated by set_input/set_output calls not yet wired | low | no |

---

## Next Step

Deploy: create doku_screen.py, human_decision_dialog.py, update main_window.py.
