artifact: deploy-output
milestone: M3
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M3-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M3-apply-output.md)
- Ziel: `Analyse` als kanonischer Work-Mode in UI und internem Zustand

## implementation_summary

- `AutoRunScreen.set_work_mode()` normalisiert jetzt eingehenden Legacy-Wert:
  - `Analyze` -> `Analyse`
  - interner Zustand `_work_mode` wird nur mit normalisiertem Wert gesetzt
  - Analyse-Panel wird nur bei `Analyse` aktiviert
- Bestehende Konsistenzbausteine bleiben aktiv:
  - `ModusScreen` zeigt `Analyse`
  - MainWindow normalisiert Modus beim Speichern in `_session_config`

## files_changed

- [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
- [M3-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M3-deploy-output.md)

## proofs

- Syntax-Check:
  - `python3 -m py_compile src/ui/screens/modus_screen.py src/ui/main_window.py src/ui/screens/auto_run_screen.py` (ok)
- Konsistenz-Check:
  - `rg` zeigt `Analyse` als UI-Wert in `modus_screen.py`
  - `rg` zeigt MainWindow-Normalisierung `Analyze` -> `Analyse`
  - `rg` zeigt interne Normalisierung in `auto_run_screen.py:set_work_mode`

## acceptance_checklist

- [x] AC-M3-01: `Analyse` in UI-Modusliste.
- [x] AC-M3-02: Session-Wert wird normalisiert als `Analyse` gespeichert.
- [x] AC-M3-03: Working-Screen setzt intern normalisierten Wert.
- [x] AC-M3-04: Datenfluss fuer Modus ueber Screenwechsel bleibt konsistent (statisch verifiziert).

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M3-discover-output.md` | immutable |
| apply-output | `docs/decisions/M3-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M3-deploy-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Keine vollautomatisierte GUI-E2E-Absicherung fuer AC-M3-04 vorhanden. | low |

## next_step

M3 Monitor durchfuehren und den Modusfluss gegen AC-M3-01..04 final abnehmen.
