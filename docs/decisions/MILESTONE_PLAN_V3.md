version: 3
status: draft
date: 2026-03-27
basis: MILESTONE_PLAN_V2.md (M5–M8 abgeschlossen)

---

# Milestone Plan V3 — DADM-UI Automation & UX Streamlining

## Ziel

Die UI wird von einem manuell gesteuerten Workflow zu einem weitgehend automatischen
Ablauf vereinfacht. Drei strukturelle Änderungen:

1. **Input-Anzeigefelder entfernen** — PhaseScreen zeigt nur noch Output; der Prompt
   wird intern gebaut und nicht mehr dem User angezeigt.
2. **Claude startet automatisch** — kein "Starte Claude"-Button; beim Eintreten in
   eine Phase startet der CLI-Lauf sofort.
3. **Human Decision als eigener Screen** — kein modales Popup mehr; AWAITING_HUMAN
   wechselt auf einen dedizierten Screen im Stack.

---

## Carried-forward risks (aus M8-Monitor)

| # | Beschreibung | Severity |
|---|---|---|
| R1 | ANSI-Escape-Codes im CLI-Output | low |
| R2 | `_phase_data` Input-Seite nicht aus Datei geladen | low |
| R3 | Rework > 2: keine automatische Eskalations-UI | low |

---

## M9 — PhaseScreen: Input entfernen + Auto-Start

**goal:** PhaseScreen zeigt nur noch Output. Claude startet automatisch beim
Screen-Wechsel in eine Phase.

**scope:**
- `src/ui/screens/phase_screen.py` — Input-Bereich entfernen, Signals aufräumen
- `src/ui/main_window.py` — Auto-Start in `_on_state_changed`, Input-Freigabe-Logik entfernen
- `src/state_machine.py` — `PHASE_INPUT_APPROVED`, `PHASE_INPUT_READY` Events entfernen
  (werden nicht mehr gebraucht); Transitions bereinigen

**constraints:**
- `_output_view`, `append_output`, `get_output`, `set_running`, `set_error` bleiben erhalten.
- `■ Stopp`-Button bleibt (User kann laufenden Prozess stoppen).
- `Output bestätigen`-Button bleibt (User gibt Output frei bevor nächste Phase startet).
- Doku-Screen: Input-Spalte entfernen, nur Output je Phase anzeigen.

**deliverables:**
- PhaseScreen ohne Input-View, ohne Input-Label, ohne `Input freigeben`-Button.
- `run_requested` Signal und `_run_btn` entfernt; Start läuft über MainWindow-internen Aufruf.
- `input_approved` Signal entfernt.
- State Machine: `PHASE_INPUT_APPROVED` und `PHASE_INPUT_READY` Events gestrichen.
- `_on_state_changed` in MainWindow startet Claude automatisch wenn State DISCOVER/APPLY/DEPLOY/MONITOR.
- DokuScreen: Input-Views entfernt, nur Output-Views je Phase.

**acceptance criteria:**
- AC-M9-01: PhaseScreen enthält keinen Input-Bereich und keinen "Input freigeben"-Button.
- AC-M9-02: Wechsel auf DISCOVER-Screen startet Claude automatisch ohne Button-Klick.
- AC-M9-03: `PHASE_INPUT_APPROVED` und `PHASE_INPUT_READY` existieren nicht mehr in State Machine.
- AC-M9-04: `■ Stopp` und `Output bestätigen` funktionieren unverändert.
- AC-M9-05: DokuScreen zeigt nur Output je Phase (kein Input).

**risks and assumptions:**
- Auto-Start beim Screen-Wechsel: falls State-Wechsel bei ABORT aufgerufen wird, darf kein Runner gestartet werden — guard nötig | low
- `_phase_data` Input-Seite (`inp`) wird nicht mehr gesetzt — Doku-Screen spart sich Input-Spalte sowieso | low

**dependencies:** M8 (abgeschlossen)

**priority:** P1

---

## M10 — Human Decision Screen

**goal:** `HumanDecisionDialog` (modales Popup) wird durch einen dedizierten
`HumanDecisionScreen` im Stack ersetzt. AWAITING_HUMAN wechselt auf diesen Screen.

**scope:**
- `src/ui/screens/human_decision_screen.py` — neuer Screen (ersetzt Dialog)
- `src/ui/widgets/human_decision_dialog.py` — wird gelöscht oder leer belassen
- `src/ui/main_window.py` — Screen in Stack einbinden, `_STATE_TO_SCREEN` erweitern,
  `_show_human_decision_dialog` ersetzen
- `src/ui/widgets/sidebar.py` — prüfen ob "human-decision" als Nav-Item ergänzt werden muss

**constraints:**
- Gleiche Logik wie HumanDecisionDialog: Radio-Buttons (approve/reject/modify/defer),
  Notiz-Feld, "Sende Entscheidung"-Button.
- `decision_submitted` und `deferred` Signals bleiben — nur als Screen-Signals statt Dialog-Signals.
- Kein `exec()` mehr — Screen wird über `_switch_screen("human-decision")` gezeigt.
- Nach Absenden: zurück zum vorherigen Phase-Screen (via `_return_state`).
- "Beende Workflow"-Button auf dem Screen vorhanden.

**deliverables:**
- `src/ui/screens/human_decision_screen.py` mit identischer Funktionalität wie Dialog.
- `_STATE_TO_SCREEN[WorkflowState.AWAITING_HUMAN] = "human-decision"`.
- `_show_human_decision_dialog()` entfernt; Logik in `_on_state_changed` integriert.
- `HumanDecisionDialog` entfernt (Datei löschen oder leeren).

**acceptance criteria:**
- AC-M10-01: Bei AWAITING_HUMAN wechselt UI auf Human-Decision-Screen (kein Popup).
- AC-M10-02: Alle vier Optionen (approve/reject/modify/defer) funktionieren wie bisher.
- AC-M10-03: Nach approve/reject/modify kehrt UI zum Phase-Screen der unterbrochenen Phase zurück.
- AC-M10-04: defer hält Screen offen, State bleibt AWAITING_HUMAN.
- AC-M10-05: "Beende Workflow" auf Human-Decision-Screen funktioniert.

**risks and assumptions:**
- Sidebar: "human-decision" als Nav-Item — prüfen ob sichtbar sein soll oder hidden | low
- `_return_state` muss korrekt gesetzt sein bevor Screen-Wechsel — bereits implementiert | low

**dependencies:** M9

**priority:** P1

---

## Hinweise / Lücken

- **Doku-Screen Input-Spalte** (M9): `_phase_data` speichert weiterhin `(inp, out)` Tupel —
  `inp` wird nach M9 nie gesetzt. `_phase_data` kann auf `dict[str, str]` vereinfacht werden
  (nur Output). Wird in M9 mit bereinigt.
- **`_make_right` Helper** in PhaseScreen wird nach Entfernung des Input-Bereichs unused —
  in M9 entfernen.
- **Sidebar Navigation**: Human-Decision-Screen sollte im Sidebar nicht als regulärer Nav-Punkt
  erscheinen — in M10 als hidden behandeln (kein Highlight, kein direkter Klick).
