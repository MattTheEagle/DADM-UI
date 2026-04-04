artifact: apply-output
milestone: M6
phase: APPLY
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/M6-discover-output.md` (closed)
- R1 aufgelöst: `claude -p "<prompt>"` ist die korrekte Syntax (Prompt = positionales Argument)
- R2 adressiert: Output-Datei wird nach `finished` Signal geschrieben
- Q1 entschieden: Output in `_phase_data` UND auf Disk (Doku-Screen bleibt im Workflow nutzbar)
- Q2 entschieden: Schreiben nach `finished` (kein streaming write — kein partielles Artefakt)
- Q3 bestätigt: Schema `{milestone_id}-{phase_lower}-output.md` konsistent

---

## Solution Design

### Fix R1 — `src/bridge/cli_runner.py`

**Problem:** `self._process.start("claude", ["-p", "--message", message])` — `--message` existiert nicht.

**Fix:** Prompt als positionales Argument nach `-p`:

```python
def start(self, project_path: str, message: str) -> None:
    # ...
    self._process.start("claude", ["-p", message])
```

Kein weiterer Umbau nötig. Alle anderen Teile von `CliRunner` bleiben unverändert.

---

### Fix R2 + Q1 — `src/ui/main_window.py`

**Problem:** Nach `finished` wird kein Artefakt geschrieben, `_phase_data` nicht aktualisiert.

**Lösung:** `_on_runner_finished` erweitern: accumulated output aus PhaseScreen lesen, in Datei schreiben, in `_phase_data` speichern.

Dazu braucht `PhaseScreen` eine neue read-only Methode:

```python
# phase_screen.py — neue public method
def get_output(self) -> str:
    return self._output_view.toPlainText()
```

Erweiterung `MainWindow._on_runner_finished`:

```python
def _on_runner_finished(self, exit_code: int, screen: PhaseScreen) -> None:
    screen.set_running(False)
    if exit_code != 0:
        screen.set_error(exit_code)
        return
    # Persist output
    output_text = screen.get_output()
    self._save_phase_output(self._current_phase, output_text)

def _save_phase_output(self, phase: str, output_text: str) -> None:
    if not self._project_path or not output_text.strip():
        return
    # 1. Disk
    phase_lower = phase.lower()
    dest = (self._project_path / "docs" / "decisions" /
            f"{self._current_milestone_id}-{phase_lower}-output.md")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(output_text, encoding="utf-8")
    # 2. in-memory für Doku-Screen
    inp, _ = self._phase_data.get(phase, ("", ""))
    self._phase_data[phase] = (inp, output_text)
```

**Dateiname:** `{milestone_id}-{phase.lower()}-output.md`
Beispiele: `M6-discover-output.md`, `M6-apply-output.md`
Konsistent mit `prompt_builder.py`-Leselogik und bestehendem Schema in `docs/decisions/`.

---

### M4-R1 teilweise behoben

`_phase_data` wird nach jedem erfolgreichen Lauf mit Output befüllt.
Input-Seite bleibt in-memory (kein Datei-Reload beim Neustart) — vollständige Lösung ist M6-Scope für Output-Seite, Input-Reload verbleibt in M6 als out-of-scope (keine Anforderung in AC).

---

### AC-M6-05 — Doku-Screen aus Datei laden

`_on_doku_requested` lädt bereits aus `_phase_data`. Da `_phase_data` nun nach jedem Lauf
befüllt wird, ist AC-M6-05 automatisch erfüllt — kein weiterer Umbau.

---

## Acceptance Criteria

```
AC-M6-01: Discover-Prompt enthält Projektbrief, Boundaries und Milestone-Ziel.
          → prompt_builder.py bereits implementiert — kein Änderungsbedarf.

AC-M6-02: Discover-Output wird in docs/decisions/{milestone_id}-discover-output.md geschrieben.
          → _save_phase_output() nach finished (Exit 0).

AC-M6-03: Apply-Prompt enthält Discover-Output als Input.
          → prompt_builder.py liest bereits {milestone_id}-discover-output.md — funktioniert
             sobald AC-M6-02 erfüllt.

AC-M6-04: Apply-Output wird in docs/decisions/{milestone_id}-apply-output.md geschrieben.
          → identisch zu AC-M6-02, gleiche Mechanik.

AC-M6-05: Doku-Screen zeigt Discover- und Apply-Input/Output aus Datei (bzw. _phase_data).
          → erfüllt durch _phase_data-Update in _save_phase_output.

AC-M6-06: CLI-Aufruf startet ohne Fehler (Exit 0 für validen Prompt).
          → Fix R1 in cli_runner.py.
```

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | `claude -p "<langer prompt>"` — Prompt-Länge kann Shell-Limits treffen (ARG_MAX). Für M6 akzeptiert: Prompts sind < 100 KB. | low | nein |
| R2 | `_output_view.toPlainText()` enthält ggf. ANSI-Escape-Codes falls claude diese ausgibt. Für M6 akzeptiert — Bereinigung ggf. in M7. | low | nein |
| R3 | Bei Exit != 0 wird kein Artefakt geschrieben — bewusste Entscheidung (kein partielles Artefakt). | info | nein |

---

## Open TBDs

| # | TBD | Priorität | Owner |
|---|---|---|---|
| T1 | Input-Seite von `_phase_data` aus Datei laden (Neustart-Resilienz) — out of scope M6, carry to M7 | nice-to-have | M7 |

---

## Files to create / modify

| Aktion | Datei |
|---|---|
| modifizieren | `src/bridge/cli_runner.py` — Fix R1: `["-p", message]` statt `["-p", "--message", message]` |
| modifizieren | `src/ui/screens/phase_screen.py` — `get_output()` ergänzen |
| modifizieren | `src/ui/main_window.py` — `_on_runner_finished` + `_save_phase_output()` ergänzen |

---

## Next Step

Deploy: Die drei Datei-Änderungen umsetzen. Danach: App starten, Discover-Phase laufen lassen, prüfen ob `docs/decisions/M6-discover-output.md` geschrieben wird.
