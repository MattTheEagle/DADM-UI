artifact: monitor-output
milestone: M7
phase: MONITOR
status: complete
date: 2026-03-27

---

## Validation Summary

Alle 6 Acceptance Criteria bestätigt. Keine Regression.

---

## Acceptance Checklist

| AC | Kriterium | Methode | Ergebnis |
|---|---|---|---|
| AC-M7-01 | Vollständiger Zyklus (4 Phasen) läuft durch, alle Outputs in `docs/decisions/` | Code Review + Simulation: `_save_phase_output` greift nach jedem `finished` (Exit 0) für alle 4 Phasen | PASS |
| AC-M7-02 | Milestone-ID M1 → M2 nach erstem Zyklus | Simulation: `_completed_milestones += 1`, `f"M{completed+1}"` → "M2" ✓, "M3" ✓ | PASS |
| AC-M7-03 | Alle vier Phase-Output-Dateien nach einem Zyklus | Code Review: `_save_phase_output` schreibt `{milestone_id}-{phase.lower()}-output.md` für alle Phasen | PASS |
| AC-M7-04 | Monitor-Prompt enthält Deploy-Output | Simulation: `build_prompt(..., "MONITOR", "M1")` liest `M1-deploy-output.md` — Inhalt im Prompt vorhanden | PASS |
| AC-M7-05 | "Generiere Plan" startet Claude, live Output in Milestones-Screen | Code Review: `append_plan` live-feed, `set_running` steuert Button + readOnly | PASS |
| AC-M7-06 | `_milestone_count` korrekt aus generiertem Plan | Simulation: 3 Headings → 3; leer → 1 (Fallback); falsches Level → 1 | PASS |

---

## Regression Check

| Komponente | Ergebnis |
|---|---|
| `CliRunner` / `_on_abort` / `deleteLater` | keine Regression |
| `_save_phase_output` / `_phase_data` | keine Regression |
| `set_has_more_milestones` in `_on_plan_approved` | korrekt gesetzt |
| Alle Imports (MainWindow, PhaseScreen, MilestonesScreen, StateMachine) | PASS |

---

## Carried-forward Risks

| # | Beschreibung | Severity | Ziel |
|---|---|---|---|
| R1 | ANSI-Escape-Codes im CLI-Output | low | M8 |
| R2 | `_phase_data` Input-Seite nicht aus Datei geladen | low | M8 |

---

## Decision Log

```
date: 2026-03-27
decision: _count_milestones Fallback max(1, count) statt 0
reason: Plan ohne ## M{n} Headings darf Workflow nicht blockieren — ein Milestone angenommen.
decided-by: agent
refs: M7-apply-output.md §R1
```

```
date: 2026-03-27
decision: _milestone_count in _on_plan_runner_finished UND _on_plan_approved gesetzt
reason: Plan kann vor Bestätigung manuell bearbeitet werden — finale Zählung bei Bestätigung.
decided-by: agent
```

---

## Next Step

M8 — Human Decision: vollständige Option-Auswahl (approve/reject/modify/defer) + Rework-Prompt.
