artifact: apply-output
milestone: M7
phase: APPLY
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/M7-discover-output.md` (closed, inkl. Scope-Erweiterung)
- Scope-Erweiterung User: Milestone-Plan wird durch Claude generiert aus projectbrief + boundaries
- `src/ui/screens/milestones_screen.py` (vollständig gelesen)
- `src/ui/main_window.py` (vollständig gelesen)
- `src/bridge/prompt_builder.py` (vollständig gelesen)
- `src/state_machine.py` (vollständig gelesen)
- `.dadm-main-framework/framework/prompts/bootstrap-prompts.md` §"Prompt chain" — Step 1
- `.dadm-main-framework/framework/core/milestones.md`
- R1/R2 aus Discover: has_more_milestones nie gesetzt, milestone_id nie inkrementiert

---

## Solution Design

### 1. `src/bridge/prompt_builder.py` — Plan-Generierungs-Prompt

Neuer `phase == "PLAN"` Handler:

```python
if phase == "PLAN":
    milestones_rules = _read(framework / "framework" / "core" / "milestones.md")
    return f"""{context_block}

## Milestone Rules
{milestones_rules}

---

# Aufgabe: Milestone-Plan erstellen

Erstelle einen vollständigen Milestone-Plan auf Basis des Projektbriefs und der Boundaries.

Regeln:
- Jeder Milestone enthält: goal, scope, constraints, deliverables, acceptance criteria,
  risks and assumptions, dependencies, priority
- Milestone-IDs folgen dem Schema M1, M2, M3 ...
- Beginne mit M1, enumeriere alle Milestones bis zum Projektabschluss
- Kein Implementierungscode — nur Planung
- Halte dich strikt an die Boundaries

Gib den Plan als Markdown aus. Jeder Milestone beginnt mit einer Überschrift `## M{n} — <Titel>`.
"""
```

---

### 2. `src/ui/screens/milestones_screen.py` — Plan-Generierung

Neue Signals:
```python
generate_requested = Signal()   # User drückt "Generiere Plan"
```

UI-Änderungen in `_build_body()`:
- Hint-Text anpassen: "Claude generiert den Plan aus Projektbrief und Boundaries."
- "Generiere Plan →" Button (primary, oben) — ersetzt bisherigen Platzhalter-Hinweis
- Bestehende `_plan_edit` bleibt — wird nach Generierung mit Claude-Output befüllt
- `set_running(running: bool)`: "Generiere Plan" deaktiviert während Lauf, Plan-Edit read-only während Lauf
- `set_error(msg: str)`: Fehlerhinweis unter Edit-Feld

Bestehende Buttons (`Plan ändern`, `Plan bestätigen`, Back-Buttons) bleiben unverändert.

Neue public methods:
```python
def set_running(self, running: bool) -> None
    # Generiere-Button: disabled/enabled
    # _plan_edit: readOnly während Lauf
def set_error(self, msg: str) -> None
def append_plan(self, line: str) -> None
    # live-feed in _plan_edit (wie append_output in PhaseScreen)
def clear_plan(self) -> None
    # leert _plan_edit vor neuem Lauf
```

---

### 3. `src/ui/main_window.py` — Plan-Generierung verdrahten

Wiring in `_connect()`:
```python
self._milestones_screen.generate_requested.connect(self._on_plan_generate_requested)
```

Neuer Handler:
```python
def _on_plan_generate_requested(self) -> None:
    if not self._project_path:
        return
    prompt = build_prompt(str(self._project_path), "PLAN", "")
    self._runner = CliRunner(self)
    self._runner.output_line.connect(self._milestones_screen.append_plan)
    self._runner.finished.connect(self._on_plan_runner_finished)
    self._milestones_screen.clear_plan()
    self._milestones_screen.set_running(True)
    self._runner.start(str(self._project_path), prompt)

def _on_plan_runner_finished(self, exit_code: int) -> None:
    self._milestones_screen.set_running(False)
    if exit_code != 0:
        self._milestones_screen.set_error(f"Fehler: Claude beendet mit Exit-Code {exit_code}")
        return
    plan_text = self._milestones_screen.get_plan()
    self._milestone_count = _count_milestones(plan_text)
    self._sm.set_has_more_milestones(self._milestone_count > 1)
```

---

### 4. Milestone-Anzahl aus Plan ermitteln

Neue Hilfsfunktion in `main_window.py` (Modulebene):
```python
import re

def _count_milestones(plan_text: str) -> int:
    """Count ## M{n} headings in plan text."""
    return len(re.findall(r'^##\s+M\d+', plan_text, re.MULTILINE))
```

`_milestone_count` als neue Instanzvariable (default `1`).

---

### 5. `src/ui/main_window.py` — Milestone-ID-Inkrement + has_more

Neue Instanzvariable:
```python
self._milestone_count: int = 1
self._completed_milestones: int = 0
```

`_on_next_milestone()` erweitern:
```python
def _on_next_milestone(self) -> None:
    self._completed_milestones += 1
    n = self._completed_milestones + 1
    self._current_milestone_id = f"M{n}"
    has_more = self._completed_milestones < self._milestone_count - 1
    self._sm.set_has_more_milestones(has_more)
    for phase in ("DISCOVER", "APPLY", "DEPLOY", "MONITOR"):
        self._phase_data[phase] = ("", "")
    self._monitor_screen.reset()
    self._sm.send(WorkflowEvent.PHASE_OUTPUT_APPROVED)  # → DISCOVER
```

`_on_monitor_output_approved()` — `has_more` aus State Machine lesen (unverändert, bereits korrekt):
```python
def _on_monitor_output_approved(self) -> None:
    has_more = self._sm._has_more_milestones
    self._monitor_screen.show_completion(has_more)
    if not has_more:
        self._sm.send(WorkflowEvent.PHASE_OUTPUT_APPROVED)
```

`_on_plan_approved()` — `_milestone_count` und `_completed_milestones` initialisieren:
```python
def _on_plan_approved(self, plan_text: str) -> None:
    self._write_milestone_plan(plan_text)
    self._milestone_count = _count_milestones(plan_text)
    self._completed_milestones = 0
    self._current_milestone_id = "M1"
    self._sm.set_has_more_milestones(self._milestone_count > 1)
    self._sm.send(WorkflowEvent.PLAN_APPROVED)
```

---

### Milestone-ID-Schema

| Zustand | `_current_milestone_id` | `_completed_milestones` |
|---|---|---|
| Plan bestätigt | M1 | 0 |
| Nach erstem Monitor-Abschluss + "Nächsten starten" | M2 | 1 |
| Nach zweitem Monitor-Abschluss + "Nächsten starten" | M3 | 2 |

---

## Acceptance Criteria

```
AC-M7-01: Vollständiger Zyklus (4 Phasen) läuft durch — alle Outputs in docs/decisions/.
          → prompt_builder DEPLOY/MONITOR bereits implementiert (M6 verifiziert), _save_phase_output greift.

AC-M7-02: Milestone-ID nach erstem Zyklus = "M1", nach zweitem = "M2".
          → _on_next_milestone setzt _current_milestone_id = f"M{_completed_milestones + 1}".

AC-M7-03: Alle vier Phase-Output-Dateien existieren nach einem Zyklus.
          → _save_phase_output schreibt nach jedem finished (Exit 0).

AC-M7-04: Monitor-Output enthält Validierungsergebnis des Deploy-Outputs.
          → prompt_builder MONITOR liest {milestone_id}-deploy-output.md.

AC-M7-05: "Generiere Plan" startet Claude, Output erscheint live in Milestones-Screen.
          → append_plan() live-feed, set_running() steuert Button.

AC-M7-06: Plan-Bestätigung setzt _milestone_count korrekt aus generiertem Plan.
          → _count_milestones(plan_text) zählt ## M{n} Headings.
```

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | Claude generiert Plan ohne `## M{n}` Headings — `_count_milestones` liefert 0, hat_more bleibt False | medium | nein — Fallback: `max(1, count)` |
| R2 | `_on_plan_runner_finished` überschreibt `_runner` — parallele Runs nicht möglich, aber nie gewollt | info | nein |
| R3 | ANSI-Escape-Codes in Plan-Output (carry-forward M6) | low | nein |

---

## Open TBDs

| # | TBD | Priorität | Owner |
|---|---|---|---|
| T1 | Input-Reload `_phase_data` bei Neustart — carry-forward | nice-to-have | M8 |
| T2 | ANSI-Bereinigung im Output | low | M8 |

---

## Files to create / modify

| Aktion | Datei |
|---|---|
| modifizieren | `src/bridge/prompt_builder.py` — `phase == "PLAN"` Handler ergänzen |
| modifizieren | `src/ui/screens/milestones_screen.py` — `generate_requested` Signal, `set_running`, `set_error`, `append_plan`, `clear_plan`, "Generiere Plan" Button |
| modifizieren | `src/ui/main_window.py` — `_on_plan_generate_requested`, `_on_plan_runner_finished`, `_count_milestones`, `_milestone_count`, `_completed_milestones`, `_on_next_milestone` erweitern, `_on_plan_approved` erweitern |

---

## Next Step

Deploy: Drei Dateien modifizieren. Danach: `_count_milestones` mit Beispiel-Plan testen.
