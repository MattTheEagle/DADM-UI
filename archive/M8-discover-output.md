artifact: discover-output
milestone: M8
phase: DISCOVER
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/MILESTONE_PLAN_V2.md` §M8
- `docs/decisions/M7-monitor-output.md` (carry-forwards R1 ANSI, R2 Input-Reload)
- `src/ui/widgets/human_decision_dialog.py` (vollständig gelesen)
- `src/ui/main_window.py` §_show_human_decision_dialog, _on_human_decision_submitted, _build_human_decision_artifact, _write_human_decision (gelesen)
- `src/bridge/prompt_builder.py` (gelesen)
- `.dadm-main-framework/framework/templates/rework-plan.md`
- `.dadm-main-framework/framework/templates/human-decision-record.md` (via main_window Artefakt-Builder)
- `.dadm-main-framework/governance/guardrails.md` — Human Decision Triggers, erlaubte Optionen
- `.dadm-main-framework/governance/rework-and-escalation.md` — Rework-Limit (default: 2 Versuche)

---

## Current-State Summary

| Item | Status |
|---|---|
| `HumanDecisionDialog` | vorhanden — zeigt Artefakt + freies Textfeld, kein Option-Select |
| `decision`-Feld in geschriebener Datei | hardcoded `"approve"` — M4-R3, nie behoben |
| `_write_human_decision` | schreibt immer `decision: approve` unabhängig von User-Eingabe |
| Rework-Prompt nach reject/modify | fehlt komplett |
| `defer`-Logik (AWAITING_HUMAN bleibt) | fehlt — Dialog wird geschlossen, State Machine wechselt immer weiter |
| `prompt_builder` Rework-Handler | fehlt |
| Rework-Limit-Tracking | fehlt |
| `_current_phase` in MainWindow | vorhanden — korrekt gesetzt via `_on_state_changed` |

---

## Inventory

| # | Name | Beschreibung | Ort | Status |
|---|---|---|---|---|
| I1 | `HumanDecisionDialog` | QDialog, Signal `decision_submitted(str)`, freies Textfeld | `src/ui/widgets/human_decision_dialog.py` | vorhanden, erweiterbar |
| I2 | `_write_human_decision(text)` | Schreibt Artefakt-Datei, decision hardcoded "approve" | `src/ui/main_window.py:367` | vorhanden, buggy |
| I3 | `_on_human_decision_submitted(text)` | Ruft _write_human_decision + sm.send(HUMAN_DECISION_SUBMITTED) | `src/ui/main_window.py:346` | vorhanden |
| I4 | `_show_human_decision_dialog()` | Erzeugt und öffnet Dialog | `src/ui/main_window.py:340` | vorhanden |
| I5 | `WorkflowEvent.HUMAN_DECISION_SUBMITTED` | Wechselt von AWAITING_HUMAN zurück zu `_return_state` | `src/state_machine.py:110` | vorhanden |
| I6 | `rework-plan.md` Template | Struktur für Rework-Prompt | `.dadm-main-framework/framework/templates/rework-plan.md` | vorhanden |
| I7 | Rework-Limit | 2 Versuche pro Finding per Phase (default) | `governance/rework-and-escalation.md` | dokumentiert |
| I8 | `QButtonGroup` / `QRadioButton` | PySide6-Widgets für Option-Auswahl | PySide6.QtWidgets | verfügbar |

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | `defer` muss Dialog offen halten oder erneut öffnen — QDialog.exec() blockiert; bei defer darf `accept()` nicht gerufen werden, stattdessen Dialog-Instanz persistent halten | medium | ja |
| R2 | Rework-Prompt startet neuen CLI-Lauf in derselben Phase — State Machine bleibt in AWAITING_HUMAN während Rework läuft, kein extra State verfügbar | medium | nein — Lösung in Apply |
| R3 | ANSI-Escape-Codes im Output (carry-forward M6/M7) | low | nein |
| R4 | Rework-Limit-Tracking: `_rework_counts` muss bei Milestone-Wechsel zurückgesetzt werden | low | nein |

---

## Open Questions

| # | Frage | Priorität | Owner |
|---|---|---|---|
| Q1 | Bei `reject`/`modify`: Rework-Prompt direkt starten oder erst State zurücksetzen? | important | agent → Apply |
| Q2 | `defer`: Dialog-Fenster persistent oder bei nächster AWAITING_HUMAN-Aktivierung neu erzeugen? | important | agent → Apply |

**Antwort Q2:** Neu erzeugen — einfacher, kein persistenter Dialog-State. Bei `defer` wird `HUMAN_DECISION_SUBMITTED` nicht gesendet; State bleibt AWAITING_HUMAN. Nächster Trigger (z.B. erneuter Klick auf "Entscheidung treffen") öffnet Dialog neu. Gilt als geklärt.

---

## Next Step

Apply: Option-Select (Radio-Buttons) in Dialog, `decision`-Feld korrekt schreiben, reject/modify → Rework-Prompt, defer → kein State-Wechsel, Rework-Limit-Tracking designen.
