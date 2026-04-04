artifact: discover-output
milestone: M7
phase: DISCOVER
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/MILESTONE_PLAN_V2.md` §M7
- `docs/decisions/M6-monitor-output.md` (carry-forwards R1 ANSI, R2 Input-Reload)
- `src/bridge/prompt_builder.py` (vollständig gelesen)
- `src/ui/main_window.py` (vollständig gelesen — `_on_next_milestone`, `_current_milestone_id`, `_save_phase_output`)
- `src/state_machine.py` (vollständig gelesen — `_has_more_milestones`, MONITOR-Transition)
- `context/setup/scope.md`, `context/setup/boundaries.md`

---

## Current-State Summary

| Item | Status |
|---|---|
| `prompt_builder` DEPLOY-Handler | vorhanden — liest `{milestone_id}-apply-output.md`, schreibt Prompt |
| `prompt_builder` MONITOR-Handler | vorhanden — liest `{milestone_id}-deploy-output.md`, schreibt Prompt |
| DEPLOY/MONITOR Output auf Disk | **fehlt** — `_save_phase_output` existiert (M6), wird von `_on_runner_finished` aufgerufen, aber `_current_phase` muss zum Zeitpunkt des `finished`-Signals korrekt gesetzt sein |
| `_current_milestone_id` | hardcoded `"M1"` — nie inkrementiert |
| `_on_next_milestone()` | vorhanden — ruft `_monitor_screen.reset()` + `sm.send(PHASE_OUTPUT_APPROVED)` → State wechselt zu DISCOVER, aber `_current_milestone_id` bleibt "M1" |
| `StateMachine._has_more_milestones` | vorhanden — aber immer `False` (nie auf `True` gesetzt) |
| `set_has_more_milestones()` | vorhanden in StateMachine — nie aufgerufen aus MainWindow |
| `_reset_phase_data_for_new_milestone()` | fehlt — `_phase_data` bei neuem Milestone nicht geleert |

---

## Inventory

| # | Name | Beschreibung | Ort | Status |
|---|---|---|---|---|
| I1 | `prompt_builder` DEPLOY | Liest apply-output, baut Deploy-Prompt | `src/bridge/prompt_builder.py:84` | vorhanden |
| I2 | `prompt_builder` MONITOR | Liest deploy-output, baut Monitor-Prompt | `src/bridge/prompt_builder.py:104` | vorhanden |
| I3 | `_save_phase_output()` | Schreibt Phase-Output auf Disk + `_phase_data` | `src/ui/main_window.py:404` | vorhanden (M6) |
| I4 | `_current_phase` | Wird in `_on_state_changed` auf `new.value` gesetzt | `src/ui/main_window.py:258` | vorhanden — korrekt |
| I5 | `_current_milestone_id` | Hardcoded `"M1"` | `src/ui/main_window.py:123` | vorhanden, **nie inkrementiert** |
| I6 | `_on_next_milestone()` | Trigger nach Monitor-Abschluss mit weiterem Milestone | `src/ui/main_window.py:375` | vorhanden, unvollständig |
| I7 | `StateMachine.set_has_more_milestones()` | Setzt `_has_more_milestones` Flag | `src/state_machine.py:77` | vorhanden, **nie aufgerufen** |
| I8 | `_phase_data` Reset | Löschen der Phase-Daten beim Milestone-Wechsel | — | **fehlt** |
| I9 | Milestone-Plan-Datei | `context/setup/milestone-plan.md` — enthält Milestone-Liste | Projektordner | vorhanden bei Setup |

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | `_has_more_milestones` ist immer `False` — "Nächsten Milestone starten" Button erscheint nie, zweiter Zyklus ist nicht erreichbar | high | ja |
| R2 | `_current_milestone_id` wird nie inkrementiert — zweiter Zyklus schreibt in dieselben Output-Dateien wie M1 | high | ja |
| R3 | `_phase_data` wird bei Milestone-Wechsel nicht geleert — Doku-Screen zeigt alten Output im neuen Milestone | low | nein |
| R4 | Milestone-Anzahl muss aus Milestone-Plan ermittelt werden — Plan-Parsing ist fehleranfällig | medium | nein (Lösung: vereinfachtes Schema in Apply) |
| R5 | ANSI-Escape-Codes im CLI-Output (carry-forward M6-R1) | low | nein |

---

## Open Questions

| # | Frage | Priorität | Owner |
|---|---|---|---|
| Q1 | Wie wird die Anzahl der Milestones bestimmt? Aus Plan-Datei parsen oder User-Eingabe? | important | agent → Apply |
| Q2 | Schema für Milestone-ID: immer `M{n}` beginnend bei 1, inkrementell nach jedem Monitor-Abschluss — korrekt? | important | agent |

**Antwort Q2:** Ja — laut V2-Plan §M7 constraints: `M{n}`, abgeleitet aus Anzahl abgeschlossener Zyklen. `M1` = erster abgeschlossener Zyklus → nach Monitor-Abschluss wird `_current_milestone_id` zu `M2`. Beim Start ist `_current_milestone_id = "M1"` (erster laufender Zyklus). Gilt als geklärt.

---

## Scope-Erweiterung (nach Discover, vor Apply)

**Entscheidung User (2026-03-27):** Milestone-Plan wird durch Claude generiert — Grundlage sind `projectbrief.md` und `boundaries.md`. Der generierte Plan wird danach im Milestones-Screen angezeigt und kann dort bearbeitet/bestätigt werden.

Auswirkung auf Q1: Milestone-Anzahl steht im Claude-generierten Plan — Parsing nach Generierung.

Auswirkung auf Scope:
- `src/bridge/prompt_builder.py` — Plan-Generierungs-Prompt ergänzen
- `src/ui/screens/milestones_screen.py` — "Generiere Plan"-Button + Ladeindikator ergänzen
- `src/ui/main_window.py` — CliRunner für Plan-Generierung verdrahten, Plan in UI laden

---

## Next Step

Apply: Vollständiges Design für (1) Plan-Generierung via Claude, (2) has_more_milestones, (3) Milestone-ID-Inkrement, (4) Milestone-Anzahl aus Plan ermitteln.
