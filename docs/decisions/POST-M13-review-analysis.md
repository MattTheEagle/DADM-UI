artifact: post-milestone-review
scope: post-M13
status: complete
date: 2026-04-01

## Findings (priorisiert)

| ID | Severity | Area | Finding | Evidence |
|---|---|---|---|---|
| P1 | medium | Prompt Robustness | `build_prompt(...)` arbeitet still weiter, auch wenn zentrale Setup-Inhalte fehlen (`projectbrief.md`, `boundaries.md`, `milestone-plan.md`). Dadurch kann ein Phasenlauf mit leerem Kontext starten statt fail-fast abzubrechen. | [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py:44), [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py:162), [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py:169) |
| P2 | medium | Maintainability | `MainWindow` ist mit ~1055 LOC ein stark gekoppelter Orchestrator (UI, Runner, Stateflow, Filesystem, Metrics). Das erhoeht das Regressionsrisiko bei jeder Aenderung. | [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py) |
| P3 | low | Runtime Hygiene | In `_on_setup_send` wird `disconnect()` ohne Zielslot genutzt. Das funktioniert, erzeugt aber RuntimeWarnings, wenn nichts verbunden ist. | [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py:363), [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py:364) |
| P4 | low | Quality Gate | Es gibt keinen automatisierten Lint/Test-Gate im Repo-Flow (nur manuelle `py_compile`-Checks in Milestones). | [main.py](/home/matt/Coding/DADM-UI/src/main.py), [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py) |

## Positiv bestaetigt (M13 Outcome)

- F1-F5 aus M13 wurden wirksam geschlossen.
- Keine offenen `high` Findings im aktuellen Stand.
- Architekturvertrag UI -> StateMachine -> Prompt Builder ist konsistenter als vor M13.
- Snapshot-Semantik fuer Tokenwerte ist jetzt explizit (`tokens_latest`).

## Systemzustand nach M13

- Build-/Syntax-Status: gruen (`py_compile` ueber zentrale Module).
- Dokumentationsstatus: Milestone-Artefakte M1-M13 vorhanden.
- Betriebsreife: gut fuer iterative Weiterentwicklung, aber mit technischem Schuldenblock bei Orchestrator-Schnitt.

## Empfehlung (naechster Zyklus)

1. Fail-fast Guard fuer Prompt-Kontext einfuehren (P1):
   - Vor Phasenstart zwingende Dateien pruefen, bei Fehlen mit klarer UI-Fehlermeldung abbrechen.
2. `MainWindow` modularisieren (P2):
   - `WorkflowController` (state/events), `RunCoordinator` (runner lifecycle), `MetricsService` (timing/tokens), `ArtifactService` (filesystem).
3. Signal-Disconnect robust machen (P3):
   - gezielte `disconnect(slot)` oder try/except mit Warnungsunterdrueckung.
4. Minimalen Quality-Gate etablieren (P4):
   - `ruff` + schneller headless Smoke-Test + `py_compile` in einem lokalen Check-Command.

## Abschlussbewertung

- Gesamt: **stabil, aber noch nicht "hardened"**.
- Prioritaet fuer unmittelbare Stabilitaet: P1.
- Prioritaet fuer mittelfristige Geschwindigkeit/Fehlerrate: P2.
