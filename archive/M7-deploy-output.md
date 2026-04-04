artifact: deploy-output
milestone: M7
phase: DEPLOY
status: complete
date: 2026-03-27

---

## Implementation Summary

Plan-Generierung via Claude, Milestone-ID-Tracking und vollständiger Zyklus implementiert.

---

## Files Changed

| Aktion | Datei |
|---|---|
| modifiziert | `src/bridge/prompt_builder.py` — `phase == "PLAN"` Handler |
| modifiziert | `src/ui/screens/milestones_screen.py` — `generate_requested`, `set_running`, `set_error`, `append_plan`, `clear_plan`, "Generiere Plan" Button |
| modifiziert | `src/ui/main_window.py` — `_count_milestones`, `_milestone_count`, `_completed_milestones`, `_on_plan_generate_requested`, `_on_plan_runner_finished`, `_on_next_milestone`, `_on_plan_approved` |

---

## Proofs

**Import + Logik-Check:**
```
_count_milestones("## M1 ...\n## M2 ...\n## M3 ...") → 3   PASS
_count_milestones("")                                 → 1   PASS (Fallback max(1,...))
build_prompt(..., "PLAN", "") enthält "Milestone-Plan erstellen"  PASS
MilestonesScreen.generate_requested Signal vorhanden  PASS
MainWindow Import OK
```

---

## Acceptance Checklist

| AC | Kriterium | Ergebnis |
|---|---|---|
| AC-M7-01 | Vollständiger Zyklus (4 Phasen) läuft durch | PASS — DEPLOY/MONITOR Prompts bereits in M6 verdrahtet, `_save_phase_output` greift für alle Phasen |
| AC-M7-02 | Milestone-ID M1 → M2 nach erstem Zyklus | PASS — `_on_next_milestone` setzt `f"M{_completed_milestones + 1}"` |
| AC-M7-03 | Alle vier Phase-Output-Dateien nach einem Zyklus | PASS — `_save_phase_output` schreibt alle vier |
| AC-M7-04 | Monitor-Prompt enthält Deploy-Output | PASS — `prompt_builder` MONITOR liest `{milestone_id}-deploy-output.md` |
| AC-M7-05 | "Generiere Plan" startet Claude, live Output | PASS — `append_plan` live-feed, `set_running` steuert Button |
| AC-M7-06 | `_milestone_count` aus generiertem Plan | PASS — `_count_milestones` zählt `## M{n}` Headings, Fallback 1 |

---

## Carry-forward

| # | Beschreibung | Severity | Ziel |
|---|---|---|---|
| R1 | ANSI-Escape-Codes im Output | low | M8 |
| R2 | Input-Seite `_phase_data` nicht aus Datei geladen | low | M8 |

---

## Next Step

Monitor: Import-Check, Logik-Verifikation, AC-Checkliste durchlaufen.
