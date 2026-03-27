artifact: deploy-output
milestone: M9
phase: DEPLOY
status: complete
date: 2026-03-27

---

## Implementation Summary

Input-Bereich entfernt, Auto-Start implementiert, State Machine bereinigt, DokuScreen vereinfacht, `_phase_data` vereinfacht.

---

## Files Changed

| Aktion | Datei |
|---|---|
| modifiziert | `src/ui/screens/phase_screen.py` |
| modifiziert | `src/state_machine.py` |
| modifiziert | `src/ui/main_window.py` |
| modifiziert | `src/ui/screens/doku_screen.py` |

---

## Proofs

```
PhaseScreen.input_approved Signal — entfernt                         OK
PhaseScreen.run_requested Signal — entfernt                          OK
PhaseScreen._input_view, _input_approve_btn, _run_btn — entfernt    OK
PhaseScreen._make_right() — entfernt                                 OK
PhaseScreen.set_input() — entfernt                                   OK
PhaseScreen.set_running() — nur _stop_btn + _output_btn              OK
PhaseScreen.reset() — kein _input_view.setPlainText mehr             OK

WorkflowEvent.PHASE_INPUT_READY — entfernt                           OK
WorkflowEvent.PHASE_INPUT_APPROVED — entfernt                        OK
_TRANSITIONS: keine PHASE_INPUT_APPROVED Einträge mehr               OK

MainWindow._connect(): input_approved, run_requested entfernt        OK
MainWindow._on_state_changed(): Auto-Start via _start_phase()        OK
MainWindow._start_phase(): ehemals _on_run_requested                 OK
MainWindow._phase_data: dict[str, str]                               OK
MainWindow._save_phase_output: direkte str-Zuweisung                 OK
MainWindow._on_doku_requested: set_phase_data(phase, out)            OK
MainWindow._on_next_milestone: phase_data[phase] = ""                OK

DokuScreen._input_views — entfernt                                   OK
DokuScreen.set_phase_data(phase, output_text) — vereinfacht          OK
```

---

## Acceptance Checklist

| AC | Kriterium | Ergebnis |
|---|---|---|
| AC-M9-01 | PhaseScreen enthält keinen Input-Bereich, keinen "Input freigeben"-Button | PASS — `_input_view`, `_input_approve_btn`, `_run_btn` entfernt |
| AC-M9-02 | Wechsel auf DISCOVER-Screen startet Claude automatisch | PASS — `_on_state_changed` ruft `_start_phase(new.value)` für alle Phase-States |
| AC-M9-03 | `PHASE_INPUT_APPROVED` und `PHASE_INPUT_READY` nicht in State Machine | PASS — beide Events und alle Transitions entfernt |
| AC-M9-04 | `■ Stopp` und `Output bestätigen` funktionieren unverändert | PASS — `_stop_btn` via `set_running`, `_output_btn` via `output_approved` Signal |
| AC-M9-05 | DokuScreen zeigt nur Output je Phase | PASS — `_input_views` entfernt, `set_phase_data` nur noch output_text |

---

## Next Step

Monitor: AC-Checkliste verifizieren.
