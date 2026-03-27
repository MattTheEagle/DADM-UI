artifact: deploy-output
milestone: M8
phase: DEPLOY
status: complete
date: 2026-03-27

---

## Implementation Summary

HumanDecisionDialog mit Option-Auswahl, korrektes decision-Feld, Rework-Prompt, defer-Logik implementiert.

---

## Files Changed

| Aktion | Datei |
|---|---|
| modifiziert | `src/ui/widgets/human_decision_dialog.py` |
| modifiziert | `src/ui/main_window.py` |
| modifiziert | `src/bridge/prompt_builder.py` |

---

## Proofs

```
HumanDecisionDialog.decision_submitted = Signal(str, str)   OK
HumanDecisionDialog.deferred = Signal(str)                  OK
build_prompt("DISCOVER_REWORK", "M1", rework_attempt=2)     OK — enthält "Versuch 2"
_write_human_decision(decision, notes) — decision: {decision} korrekt eingesetzt  OK
_rework_counts = {} in _on_next_milestone                   OK
_on_human_decision_deferred, _start_rework vorhanden        OK
MainWindow Import                                           OK
```

---

## Acceptance Checklist

| AC | Kriterium | Ergebnis |
|---|---|---|
| AC-M8-01 | Alle vier Optionen wählbar, korrekt in Datei | PASS — Radio-Buttons + `decision: {decision}` |
| AC-M8-02 | approve → nächster Zustand | PASS — `sm.send(HUMAN_DECISION_SUBMITTED)` |
| AC-M8-03 | reject/modify → Rework-Prompt, max. 2 Versuche | PASS — `_start_rework`, `_rework_counts <= 2` |
| AC-M8-04 | defer → AWAITING_HUMAN bleibt, kein State-Wechsel | PASS — `deferred` Signal, kein `sm.send()` |

---

## Carry-forward

| # | Beschreibung | Severity |
|---|---|---|
| R1 | ANSI-Escape-Codes im CLI-Output | low |
| R2 | Input-Seite `_phase_data` nicht aus Datei geladen | low |
| R3 | Rework > 2: keine automatische Eskalations-UI | low |

---

## Next Step

Monitor: AC-Checkliste verifizieren.
