artifact: discover-output
milestone: M7
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M7-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M6-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M6-monitor-output.md)
- Gepruefter Ist-Code:
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [setup_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/setup_screen.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)

## Current-State Summary

- relevant:
  - State Machine enthaelt zentrale Events `PHASE_OUTPUT_APPROVED`, `HUMAN_DECISION_REQUIRED`, `HUMAN_DECISION_SUBMITTED`.
  - UI-Buttons sind auf MainWindow-Handler verdrahtet; Transitionen laufen ueber `self._sm.send(...)`.
  - Prompt Builder wird bei Setup, Plan und Phasenstart deterministisch ueber `build_prompt(...)` aufgerufen.
  - Milestone-Plan-Speicherung (`_write_milestone_plan`) und Phasenoutput-Speicherung (`_save_phase_output`) sind bereits implementiert.
- relevant, aber lueckig:
  - Es gibt keinen expliziten Event-Vertrag mit Event-Namen, Payload-Schema, Vorbedingungen und Nachbedingungen.
  - `Senden` ist aktuell UI-spezifisch (`send_requested`, `submit_requested`) und nicht als fachliches Event im State-Machine-Vertrag modelliert.
  - Payload-Validierung fehlt: `StateMachine.send()` nimmt nur ein Event, keine Nutzdaten.
  - `HUMAN_DECISION_SUBMITTED` nutzt Freitext-Parsing in MainWindow, ohne formales Schema/Validator.
  - Prompt Builder erkennt `milestone-plan.md` und Phasenwechsel indirekt ueber Aufrufzeitpunkt, aber ohne expliziten Triggervertrag.
- already aligned:
  - Keine direkte UI<->KI-Kommunikation: Kommunikation laeuft ueber MainWindow + Runner + Prompt Builder.

## Event Flow (Ist)

| Trigger | UI Signal | MainWindow Handler | StateMachine Event | PromptBuilder Interaction | Side Effects |
|---|---|---|---|---|---|
| Setup `Senden` | `SetupScreen.send_requested(str)` | `_on_setup_send` | none | `build_prompt(..., phase="SETUP")` nur beim ersten Send | Runner-Start, Setup-Konversation |
| Phase `Senden` | `AutoRunScreen.submit_requested(str)` | `_on_working_submit` | `HUMAN_DECISION_SUBMITTED` nur in `AWAITING_HUMAN` | kein direkter `build_prompt` Aufruf fuer normales Senden | schreibt Human-Decision oder nur Echo |
| `Output bestaetigen` | `AutoRunScreen.output_approved` | `_on_working_output_approved` | `PHASE_OUTPUT_APPROVED` (oder Monitor-Sonderpfad) | naechster Prompt in `_start_phase` | Output persistiert, Phasewechsel |
| HD Trigger aus KI-Output | none (text pattern) | `_on_runner_finished` | `HUMAN_DECISION_REQUIRED` | none | Wechsel nach `AWAITING_HUMAN` |
| Human Decision Submit | `submit_requested(str)` | `_on_human_decision_submitted` | `HUMAN_DECISION_SUBMITTED` | optional Rework via `build_prompt(..., *_REWORK)` | Datei `human-decision-*.md`, Rework/Return |

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Event Enum | Definiert fachliche Events inkl. `PHASE_OUTPUT_APPROVED`, `HUMAN_DECISION_SUBMITTED` | `src/state_machine.py` | present |
| I2 | Transition-Tabelle | Definiert Kern-Transitionen je State | `src/state_machine.py` | present |
| I3 | Event-Dispatcher | `send(event)` ohne Payload/Validator | `src/state_machine.py` | present, limited |
| I4 | Setup-Senden Contract | Signal `send_requested(str)` | `src/ui/screens/setup_screen.py` | present |
| I5 | Phase-Senden Contract | Signal `submit_requested(str)` | `src/ui/screens/auto_run_screen.py` | present |
| I6 | Output-Approve Contract | Signal `output_approved` + Handler | `src/ui/screens/auto_run_screen.py`, `src/ui/main_window.py` | present |
| I7 | Human Decision Contract | Freitext-Entscheidung + Dateiablage | `src/ui/main_window.py` | present, weakly typed |
| I8 | Prompt Trigger Setup/Phase | `build_prompt` bei Setup-Start und Phasenstart | `src/ui/main_window.py` | present |
| I9 | Plan-Speicherung | `context/setup/milestone-plan.md` schreiben | `src/ui/main_window.py` | present |
| I10 | Plan-/Phase-Erkennung im Prompt Builder | Dateilesen `milestone-plan.md`, milestone/phase-inputs | `src/bridge/prompt_builder.py` | present, implicit |

## Dependencies

| # | Dependency | Version | Status |
|---|---|---|---|
| D1 | Qt Signals/Slots (`PySide6`) | project local | present |
| D2 | State Machine API (`send(event)`) | project local | present |
| D3 | Dateisystempersistenz `context/setup` und `docs/decisions` | stdlib (`Path`) | present |
| D4 | Prompt Builder (`build_prompt`) | project local | present |
| D5 | Runner-Abstraktion (`CliRunner`/`CodexRunner`) | project local | present |

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Kein formaler Payload-Vertrag kann zu inkonsistentem Verhalten bei `Senden`/HD fuehren. | high | yes |
| R2 | Event-Idempotenz ist nicht explizit abgesichert; doppelte Events koennen ungewollte Transitionen ausloesen. | high | yes |
| R3 | Prompt Builder reagiert auf Plan-/Phasenwechsel nur implizit ueber Call-Sites, nicht ueber deklarierte Trigger. | medium | yes |
| R4 | Human-Decision-Erkennung via Output-String-Matching ist fragil gegen Prompt-/Spracheaenderungen. | medium | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Soll `Senden` als fachliches Event (`USER_MESSAGE_SUBMITTED`) in `WorkflowEvent` aufgenommen werden oder UI-intern bleiben? | blocking | human |
| Q2 | Welches minimale Payload-Schema soll fuer `HUMAN_DECISION_SUBMITTED` gelten (z. B. `decision`, `notes`, `phase`, `milestone`)? | blocking | human |
| Q3 | Soll Event-Idempotenz in StateMachine (`guard`) oder im MainWindow (`dedupe`) umgesetzt werden? | important | human |
| Q4 | Wie soll die explizite Erkennung von `Milestone-Plan gespeichert` und `Phase gewechselt` technisch verankert werden: State-Machine-Hook oder Prompt-Builder-Trigger-API? | blocking | human |

## Next Step

In `M7 Apply` den verbindlichen Event-Vertrag definieren (Eventliste, Payload-Schema, Vor-/Nachbedingungen), danach die minimalen Guards in StateMachine/MainWindow implementieren und Prompt-Trigger fuer Plan-Speicherung sowie Phasenwechsel explizit machen.
