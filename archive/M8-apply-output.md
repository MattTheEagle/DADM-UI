artifact: apply-output
milestone: M8
phase: APPLY
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/M8-discover-output.md` (closed)
- Q2 entschieden: `defer` → Dialog nicht schließen, kein State-Wechsel; Dialog bleibt offen
- Q1 entschieden: `reject`/`modify` → Artefakt schreiben, State zurück zur Phase, Rework-Prompt starten
- R1 (defer) aufgelöst: Dialog-Instanz erhält neue `deferred`-Signal-Option statt `accept()`
- `src/ui/widgets/human_decision_dialog.py` (gelesen)
- `src/ui/main_window.py` §_show_human_decision_dialog ff. (gelesen)
- `governance/rework-and-escalation.md` — Limit 2 Versuche

---

## Solution Design

### 1. `src/ui/widgets/human_decision_dialog.py` — Option-Auswahl

Neues Import: `QRadioButton`, `QButtonGroup`

Neue Signals:
```python
decision_submitted = Signal(str, str)  # (decision: str, notes: str)
```
Bricht Kompatibilität mit altem `Signal(str)` — MainWindow wird angepasst.

UI-Umbau:
```
[Artefakt-Anzeige]          (unverändert)

Entscheidung:
  ○ Approve   ○ Reject   ○ Modify   ○ Defer

Notizen:
  [QTextEdit — Freitext]

                    [Sende Entscheidung]  (disabled bis Option gewählt)
```

Logik:
- `_send_btn` enabled sobald eine Option gewählt ist (nicht mehr textChanged)
- `_on_send()`:
  - `approve` / `reject` / `modify` → emit `decision_submitted(decision, notes)` + `self.accept()`
  - `defer` → emit `decision_submitted("defer", notes)` + `self.reject()` (Dialog schließt, aber kein accept → Caller unterscheidet)

Alternativer Ansatz für `defer`: eigenes Signal `deferred = Signal(str)` und kein `accept()`/`reject()` — sauberer, da `exec()` in MainWindow den Return-Code auswertet. Gewählt: **`deferred`-Signal**, da `reject()` in Qt üblicherweise "abgebrochen" bedeutet.

```python
decision_submitted = Signal(str, str)   # (decision, notes) — approve/reject/modify
deferred = Signal(str)                  # (notes) — defer
```

`_on_send()`:
```python
def _on_send(self) -> None:
    decision = self._button_group.checkedButton().text().lower()
    notes = self._notes_input.toPlainText().strip()
    if decision == "defer":
        self.deferred.emit(notes)
        # Dialog bleibt offen — kein accept()/reject()
    else:
        self.decision_submitted.emit(decision, notes)
        self.accept()
```

---

### 2. `src/ui/main_window.py` — Decision-Handling

Neue Instanzvariablen:
```python
self._rework_counts: dict[str, int] = {}   # {phase: attempt_count}
self._decision_dialog: HumanDecisionDialog | None = None
```

`_show_human_decision_dialog()` — Dialog persistent halten für defer:
```python
def _show_human_decision_dialog(self) -> None:
    artifact = self._build_human_decision_artifact()
    self._decision_dialog = HumanDecisionDialog(artifact, self)
    self._decision_dialog.decision_submitted.connect(self._on_human_decision_submitted)
    self._decision_dialog.deferred.connect(self._on_human_decision_deferred)
    self._decision_dialog.exec()
    self._decision_dialog = None
```

`_on_human_decision_submitted(decision, notes)`:
```python
def _on_human_decision_submitted(self, decision: str, notes: str) -> None:
    self._write_human_decision(decision, notes)
    if decision in ("reject", "modify"):
        phase = self._current_phase
        self._rework_counts[phase] = self._rework_counts.get(phase, 0) + 1
        self._sm.send(WorkflowEvent.HUMAN_DECISION_SUBMITTED)  # → zurück zur Phase
        if self._rework_counts[phase] <= 2:
            self._start_rework(phase)
        # > 2: Eskalation — kein weiterer Rework, User muss manuell entscheiden
    else:  # approve
        self._sm.send(WorkflowEvent.HUMAN_DECISION_SUBMITTED)  # → zurück zur Phase
```

`_on_human_decision_deferred(notes)`:
```python
def _on_human_decision_deferred(self, notes: str) -> None:
    self._write_human_decision("defer", notes)
    # State bleibt AWAITING_HUMAN — kein sm.send()
```

`_start_rework(phase)` — Rework-Prompt starten:
```python
def _start_rework(self, phase: str) -> None:
    screen = self._phase_screen_for(phase)
    rework_prompt = build_prompt(
        str(self._project_path), f"{phase}_REWORK",
        self._current_milestone_id,
        rework_attempt=self._rework_counts[phase]
    )
    if self._runner:
        self._runner.deleteLater()
    self._runner = CliRunner(self)
    self._runner.output_line.connect(screen.append_output)
    self._runner.finished.connect(
        lambda code: self._on_runner_finished(code, screen, phase)
    )
    screen.set_running(True)
    self._runner.start(str(self._project_path), rework_prompt)
```

`_write_human_decision(decision, notes)` — Signatur anpassen:
```python
def _write_human_decision(self, decision: str, notes: str) -> None:
    # schreibt decision und notes korrekt ins Artefakt
```

`_on_next_milestone()` — `_rework_counts` leeren:
```python
self._rework_counts = {}
```

---

### 3. `src/bridge/prompt_builder.py` — Rework-Prompt

Neuer Handler `phase == "{PHASE}_REWORK"` (z.B. `"DISCOVER_REWORK"`):

```python
if phase.endswith("_REWORK"):
    base_phase = phase.replace("_REWORK", "")
    rework_template = _read(framework / "framework" / "templates" / "rework-plan.md")
    phase_output = _read(decisions / f"{milestone_id}-{base_phase.lower()}-output.md")
    return f"""{context_block}

## Bisheriger {base_phase}-Output
{phase_output}

---

# Aufgabe: Rework — {base_phase} {milestone_id} (Versuch {kwargs.get('rework_attempt', 1)})

Die Human Decision hat reject oder modify ergeben. Überarbeite den {base_phase}-Output.

Regeln:
- Behalte alles was korrekt ist
- Korrigiere nur was die Entscheidung adressiert
- Kein Scope-Creep

Rework-Template:
{rework_template}
"""
```

`build_prompt` Signatur erweitern: `**kwargs` für `rework_attempt`.

---

## Acceptance Criteria

```
AC-M8-01: Alle vier Optionen wählbar und korrekt in Datei geschrieben.
          → Radio-Buttons + _write_human_decision(decision, notes)

AC-M8-02: approve → nächster Zustand (HUMAN_DECISION_SUBMITTED → _return_state).
          → _on_human_decision_submitted: sm.send für approve

AC-M8-03: reject/modify → Rework-Prompt in aktueller Phase, max. 2 Versuche.
          → _start_rework(), _rework_counts

AC-M8-04: defer → AWAITING_HUMAN bleibt, Dialog schließt, kein State-Wechsel.
          → deferred Signal, kein sm.send()
```

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | `build_prompt` Signatur-Änderung (`**kwargs`) bricht keine bestehenden Aufrufe — alle bisherigen Calls übergeben kein `rework_attempt` | low | nein |
| R2 | Rework > 2: kein automatischer Eskalations-Dialog — User muss manuell vorgehen. Für M8 akzeptiert. | low | nein |
| R3 | ANSI-Escape-Codes (carry-forward) | low | nein |

---

## Files to create / modify

| Aktion | Datei |
|---|---|
| modifizieren | `src/ui/widgets/human_decision_dialog.py` — Radio-Buttons, zwei Signals |
| modifizieren | `src/ui/main_window.py` — `_rework_counts`, `_decision_dialog`, `_on_human_decision_submitted`, `_on_human_decision_deferred`, `_start_rework`, `_write_human_decision`, `_on_next_milestone` |
| modifizieren | `src/bridge/prompt_builder.py` — `**kwargs`, `_REWORK`-Handler |

---

## Next Step

Deploy: Drei Dateien modifizieren. Zuerst Dialog, dann MainWindow, dann prompt_builder.
