artifact: apply-output
milestone: M9
phase: APPLY
status: complete
date: 2026-03-27

---

## Design Summary

Vier Dateien werden geändert. Kein neues File.

---

## phase_screen.py — Änderungen

### Entfernen
- `input_approved = Signal()` (Zeile 38)
- `run_requested = Signal(str)` (Zeile 43)
- `stop_requested = Signal()` (Zeile 44)
- `_build_body()` Input-Sektion komplett: `input_lbl`, `_input_view`, `input_row` mit `_run_btn`, `_input_approve_btn` (Zeilen 95–123)
- `_make_right()` statische Methode (Zeilen 185–194)
- `set_input()` (Zeilen 198–199)

### Anpassen
- `set_running(running)`: `_run_btn` und `_input_approve_btn` Zeilen entfernen → nur `_stop_btn` und `_output_btn` steuern
- `reset()`: `self._input_view.setPlainText("")` entfernen

### Bleibt erhalten
- `output_approved`, `next_milestone_requested`, `doku_requested`, `abort_requested`
- `_output_view`, `append_output`, `get_output`, `set_running`, `set_error`, `show_completion`, `reset`
- `_stop_btn` (Sichtbarkeit über `set_running` gesteuert)
- `_output_btn` ("Output bestätigen")

---

## state_machine.py — Änderungen

### Entfernen
- `PHASE_INPUT_READY = "PHASE_INPUT_READY"` (Zeile 22)
- `PHASE_INPUT_APPROVED = "PHASE_INPUT_APPROVED"` (Zeile 23)
- In `_TRANSITIONS`: alle vier `PHASE_INPUT_APPROVED` Self-loop-Einträge (Zeilen 41, 45, 49, 53)

### Bleibt erhalten
- Alle anderen Events und Transitions unverändert

---

## main_window.py — Änderungen

### `_connect()` — Entfernen
- Alle 4 `input_approved` Verdrahtungen (Non-MONITOR loop + MONITOR einzeln)
- Alle 4 `run_requested` Verdrahtungen (Non-MONITOR loop + MONITOR einzeln)
- Alle 4 `stop_requested` Verdrahtungen (Non-MONITOR loop + MONITOR einzeln)

### `_on_state_changed()` — Auto-Start ergänzen
```python
PHASE_STATES = {WorkflowState.DISCOVER, WorkflowState.APPLY,
                WorkflowState.DEPLOY, WorkflowState.MONITOR}

def _on_state_changed(self, _old, new):
    self._update_state_label(new)
    if new in PHASE_STATES:
        self._current_phase = new.value
        screen_key = _STATE_TO_SCREEN[new]
        self._switch_screen(screen_key)
        self._start_phase(new.value)   # Auto-Start
        return
    if new == WorkflowState.AWAITING_HUMAN:
        self._show_human_decision_dialog()
        return
    screen_key = _STATE_TO_SCREEN.get(new)
    if screen_key is not None:
        self._switch_screen(screen_key)
```

### `_start_phase(phase_name)` — neuer interner Helper (ersetzt `_on_run_requested`)
```python
def _start_phase(self, phase_name: str) -> None:
    if not self._project_path:
        return
    if self._runner and self._runner.is_running:
        return
    screen = self._phase_screen_for(phase_name)
    prompt = build_prompt(str(self._project_path), phase_name, self._current_milestone_id)
    if self._runner:
        self._runner.deleteLater()
    self._runner = CliRunner(self)
    self._runner.output_line.connect(screen.append_output)
    self._runner.finished.connect(
        lambda code: self._on_runner_finished(code, screen, phase_name)
    )
    screen.set_running(True)
    self._runner.start(str(self._project_path), prompt)
```

### `_on_run_requested` — entfernen
Wird nicht mehr benötigt. `_start_rework` ruft `_start_phase`-ähnliche Logik bereits direkt auf — kein Umbau nötig (bleibt eigenständig wegen `_REWORK` Phase-Name).

### `_on_stop_requested()` — entfernen
Kein Signal mehr; stattdessen `stop_requested` direkt in `_connect` verbleiben nur für `_stop_btn` → Signal aus PhaseScreen wird nicht mehr gebraucht da `stop_requested` aus PhaseScreen entfernt wird. Statt Handler in MainWindow: PhaseScreen `_on_stop_clicked` emittiert `stop_requested` → entfernen.

**Lösung:** PhaseScreen `_on_stop_clicked` ruft `stop_requested` nicht mehr via Signal auf, sondern das Signal wird entfernt. `_stop_btn.clicked` in PhaseScreen muss den Stop anderweitig auslösen.

**Einfachere Lösung:** `stop_requested` Signal bleibt in PhaseScreen (es steuert den internen Stop-Button), aber wird nicht mehr aus `_connect()` mit `_on_stop_requested` verdrahtet — stattdessen direkt im `_connect` verdrahtet: `screen.stop_requested.connect(self._on_stop_requested)`.

**Finale Entscheidung:** `stop_requested` Signal bleibt in PhaseScreen. Verdrahtung in `_connect()` bleibt. Nur `run_requested`, `input_approved` werden entfernt.

### `_phase_data` Typ vereinfachen
```python
# Alt:
self._phase_data: dict[str, tuple[str, str]] = {p: ("", "") for p in (...)}

# Neu:
self._phase_data: dict[str, str] = {p: "" for p in ("DISCOVER", "APPLY", "DEPLOY", "MONITOR")}
```

### `_save_phase_output()` anpassen
```python
# Alt:
inp, _ = self._phase_data.get(phase, ("", ""))
self._phase_data[phase] = (inp, output_text)

# Neu:
self._phase_data[phase] = output_text
```

### `_on_doku_requested()` anpassen
```python
# Alt:
for phase, (inp, out) in self._phase_data.items():
    self._doku_screen.set_phase_data(phase, inp, out)

# Neu:
for phase, out in self._phase_data.items():
    self._doku_screen.set_phase_data(phase, out)
```

### `_on_next_milestone()` anpassen
```python
# Alt:
for phase in self._phase_data:
    self._phase_data[phase] = ("", "")

# Neu:
for phase in self._phase_data:
    self._phase_data[phase] = ""
```

---

## doku_screen.py — Änderungen

### Entfernen
- `self._input_views: dict[str, QPlainTextEdit] = {}` (Zeile 29)
- In der Loop: `in_lbl`, `in_view`, `bl.addWidget(in_view)`, `self._input_views[phase] = in_view` (Zeilen 54–63)

### `set_phase_data()` Signatur vereinfachen
```python
# Alt:
def set_phase_data(self, phase: str, input_text: str, output_text: str) -> None:
    if phase in self._input_views:
        self._input_views[phase].setPlainText(input_text)
        self._output_views[phase].setPlainText(output_text)

# Neu:
def set_phase_data(self, phase: str, output_text: str) -> None:
    if phase in self._output_views:
        self._output_views[phase].setPlainText(output_text)
```

---

## Acceptance Checklist (Vorbereitung)

| AC | Kriterium |
|---|---|
| AC-M9-01 | PhaseScreen hat keinen Input-Bereich, keinen "Input freigeben"-Button |
| AC-M9-02 | Wechsel auf DISCOVER-Screen startet Claude automatisch ohne Button-Klick |
| AC-M9-03 | `PHASE_INPUT_APPROVED` und `PHASE_INPUT_READY` nicht mehr in StateMachine |
| AC-M9-04 | `■ Stopp` und `Output bestätigen` funktionieren unverändert |
| AC-M9-05 | DokuScreen zeigt nur Output je Phase |

---

## Next Step

Deploy: Implementierung gemäß diesem Design.
