artifact: discover-output
milestone: M9
phase: DISCOVER
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/MILESTONE_PLAN_V3.md` §M9
- `src/ui/screens/phase_screen.py` (vollständig gelesen)
- `src/ui/main_window.py` §_connect, _on_state_changed, _on_run_requested (gelesen)
- `src/ui/screens/doku_screen.py` (vollständig gelesen)
- `src/ui/widgets/sidebar.py` (vollständig gelesen)
- `src/state_machine.py` (vollständig gelesen)

---

## Current-State Summary

| Item | Status |
|---|---|
| `PhaseScreen._input_view` | vorhanden — QPlainTextEdit read-only, 140px min |
| `PhaseScreen._input_approve_btn` | vorhanden — "Input freigeben →" |
| `PhaseScreen._run_btn` | vorhanden — "Starte Claude →", manuell |
| `PhaseScreen.input_approved` Signal | vorhanden — wird in MainWindow verdrahtet |
| `PhaseScreen.run_requested` Signal | vorhanden — MainWindow startet CLI auf Empfang |
| `PhaseScreen._make_right` | vorhanden — unused nach M9 |
| `PhaseScreen.set_input()` | vorhanden — wird von niemand mehr aufgerufen nach M9 |
| `_connect()` in MainWindow | verdrahtet `input_approved` → `PHASE_INPUT_APPROVED` für alle 4 Screens |
| `_connect()` in MainWindow | verdrahtet `run_requested` → `_on_run_requested` für alle 4 Screens |
| `_on_state_changed` | setzt `_current_phase`, ruft `_show_human_decision_dialog` oder `_switch_screen` |
| `_on_run_requested` | startet CLI manuell auf Signal |
| `WorkflowEvent.PHASE_INPUT_APPROVED` | vorhanden, in Transitions für alle 4 Phasen |
| `WorkflowEvent.PHASE_INPUT_READY` | vorhanden, in keiner Transition verwendet (bereits dead code) |
| `DokuScreen._input_views` | vorhanden — 4x QPlainTextEdit für Input je Phase |
| `_phase_data` | `dict[str, tuple[str, str]]` — (inp, out); inp wird nach M9 nie gesetzt |

---

## Inventory

| # | Name | Beschreibung | Ort | Status |
|---|---|---|---|---|
| I1 | `PhaseScreen._input_view` | QPlainTextEdit Input-Anzeige | `phase_screen.py:100` | zu entfernen |
| I2 | `PhaseScreen._input_approve_btn` | "Input freigeben" Button | `phase_screen.py:119` | zu entfernen |
| I3 | `PhaseScreen._run_btn` | "Starte Claude" Button | `phase_screen.py:109` | zu entfernen |
| I4 | `PhaseScreen.input_approved` Signal | Input-Freigabe-Signal | `phase_screen.py:38` | zu entfernen |
| I5 | `PhaseScreen.run_requested` Signal | Manueller Start-Signal | `phase_screen.py:43` | zu entfernen |
| I6 | `PhaseScreen.set_input()` | Setzt Input-View-Text | `phase_screen.py:198` | zu entfernen |
| I7 | `PhaseScreen._make_right` | Helper für rechts-aligned Button-Row | `phase_screen.py:185` | zu entfernen (unused) |
| I8 | `PhaseScreen.set_running()` | Steuert run/stop-Button-Sichtbarkeit | `phase_screen.py:210` | anpassen — nur noch _stop_btn |
| I9 | `WorkflowEvent.PHASE_INPUT_APPROVED` | Transition-Event | `state_machine.py:23` | zu entfernen |
| I10 | `WorkflowEvent.PHASE_INPUT_READY` | Event, nirgends ausgelöst | `state_machine.py:22` | zu entfernen (dead code) |
| I11 | `_TRANSITIONS` — `PHASE_INPUT_APPROVED` Einträge | Self-loop für alle 4 Phasen | `state_machine.py:41-54` | zu entfernen |
| I12 | `_connect()` input_approved Verdrahtungen | 4x Lambda in MainWindow | `main_window.py:238-252` | zu entfernen |
| I13 | `_connect()` run_requested Verdrahtungen | 4x in MainWindow | `main_window.py:246-257` | zu entfernen |
| I14 | `_on_run_requested` | Manueller CLI-Start Handler | `main_window.py` | umbauen → intern aufgerufen |
| I15 | `_on_state_changed` | Kein Auto-Start | `main_window.py:265` | Auto-Start ergänzen |
| I16 | `DokuScreen._input_views` | 4x Input-QPlainTextEdit | `doku_screen.py:29` | zu entfernen |
| I17 | `DokuScreen.set_phase_data()` | Befüllt input + output | `doku_screen.py:103` | anpassen — nur output |
| I18 | `_phase_data` Typ | `dict[str, tuple[str,str]]` | `main_window.py:131` | vereinfachen → `dict[str, str]` |

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | Auto-Start in `_on_state_changed`: bei ABORT wechselt State auf SETUP — kein Phase-State, kein Auto-Start. Guard: nur starten wenn new in PHASE_STATES | low | nein |
| R2 | Auto-Start bei Rework: `_start_rework` ruft `_on_run_requested` intern auf — nach M9 direkt aufgerufen, kein Signal mehr nötig | low | nein |
| R3 | `set_running(True)` in PhaseScreen referenziert `_run_btn` und `_input_approve_btn` — nach deren Entfernung muss `set_running` angepasst werden | medium | ja |
| R4 | `reset()` in PhaseScreen setzt `_input_view` zurück — nach Entfernung anpassen | low | nein |
| R5 | ANSI-Escape-Codes (carry-forward) | low | nein |

---

## Open Questions

Keine — Scope ist klar definiert.

---

## Next Step

Apply: Vollständiges Design für PhaseScreen-Umbau, State-Machine-Bereinigung, MainWindow Auto-Start, DokuScreen-Vereinfachung und `_phase_data`-Typ-Änderung.
