artifact: apply-output
milestone: M3
phase: APPLY
status: complete
date: 2026-03-26

---

## Input Summary

- `docs/decisions/M3-discover-output.md` (closed)
- R1 resolved: Monitor uses two-step completion flow

---

## Solution Design

### PhaseScreen(QWidget) — generic, parametrized by phase_name

```
phase_name: str                    "DISCOVER" | "APPLY" | "DEPLOY" | "MONITOR"

Signals:
  input_approved    = Signal()
  output_approved   = Signal()     non-MONITOR: fires PHASE_OUTPUT_APPROVED directly
                                   MONITOR: fires after completion view confirmed
  next_milestone_requested = Signal()   MONITOR only — user confirms next milestone
  doku_requested    = Signal()
  abort_requested   = Signal()

Layout (QVBoxLayout, no margins):
  header bar (56px, #181825):
    [phase title bold]  [stretch]  ["Zeige Doku"]  ["Beende Workflow" danger]
  separator
  body (QVBoxLayout, 40px margins):
    "Input" label (section header)
    input_view: QPlainTextEdit read-only, 160px min height
    "Input freigeben" button → input_approved (right-aligned)
    separator line
    "Output" label (section header)
    output_view: QPlainTextEdit read-only, 160px min height
    MONITOR only: "Beendet Milestone" hint label (info color)
    "Output bestätigen" button → _on_output_approved (right-aligned)
    completion_widget (hidden until show_completion called, MONITOR only):
      "Milestone abgeschlossen ✓" label (green)
      "Nächsten Milestone starten" button (if has_more) → next_milestone_requested
        OR "Workflow abgeschlossen" label (if not has_more)

Methods:
  set_input(text: str)   → input_view.setPlainText(text)
  set_output(text: str)  → output_view.setPlainText(text)
  show_completion(has_more: bool)   MONITOR only
    hides "Output bestätigen", shows completion_widget
```

### MONITOR two-step completion flow

```
User clicks "Output bestätigen" on MONITOR screen
  → output_approved signal
  → main window: _on_monitor_output_approved()
      calls monitor_screen.show_completion(sm._has_more_milestones)
      does NOT yet call sm.send(PHASE_OUTPUT_APPROVED)

User clicks "Nächsten Milestone starten"
  → next_milestone_requested signal
  → main window: sm.send(PHASE_OUTPUT_APPROVED) → DISCOVER → navigate to discover

If has_more=False: no button shown; user uses "Beende Workflow" to exit
```

### Main window additions

```
_discover_screen: PhaseScreen("DISCOVER")
_apply_screen:    PhaseScreen("APPLY")
_deploy_screen:   PhaseScreen("DEPLOY")
_monitor_screen:  PhaseScreen("MONITOR")

Wiring per non-MONITOR phase screen (s, event_state):
  s.input_approved  → sm.send(PHASE_INPUT_APPROVED)
  s.output_approved → sm.send(PHASE_OUTPUT_APPROVED)  [auto-navigates]
  s.doku_requested  → _switch_screen("doku")
  s.abort_requested → _on_abort()

Wiring for MONITOR:
  input_approved        → sm.send(PHASE_INPUT_APPROVED)
  output_approved       → _on_monitor_output_approved()   [deferred]
  next_milestone_requested → sm.send(PHASE_OUTPUT_APPROVED)  [→ DISCOVER]
  doku_requested        → _switch_screen("doku")
  abort_requested       → _on_abort()
```

---

## Acceptance Criteria

```
AC-M3-01: DISCOVER screen shown when state = DISCOVER; sidebar highlights "discover".
AC-M3-02: "Input freigeben" fires PHASE_INPUT_APPROVED; state stays DISCOVER.
AC-M3-03: "Output bestätigen" on DISCOVER fires PHASE_OUTPUT_APPROVED; state → APPLY; screen → apply.
AC-M3-04: Full cycle DISCOVER→APPLY→DEPLOY→MONITOR completes without error.
AC-M3-05: MONITOR "Output bestätigen" shows completion view; does NOT immediately navigate.
AC-M3-06: "Nächsten Milestone starten" fires PHASE_OUTPUT_APPROVED; state → DISCOVER when has_more=True.
AC-M3-07: When has_more=False, MONITOR "Output bestätigen" → state → COMPLETED; completion label shown.
AC-M3-08: "Zeige Doku" on any phase screen switches to doku placeholder.
AC-M3-09: "Beende Workflow" on any phase screen fires ABORT_WORKFLOW; returns to Start.
```

---

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Doku screen is placeholder — navigation works, content empty | info | no |

---

## Next Step

Deploy: create `src/ui/screens/phase_screen.py`, update main_window.py to wire all 4 instances.
