artifact: deploy-output
milestone: M5
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M5-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M5-apply-output.md)
- Ziel: Milestone-Setup-Flow klar benennen, ohne Event- oder Logikumbau

## implementation_summary

- Modus-CTA konkretisiert:
  - Button-Label von `Weiter ->` auf `Starte Setup ->` geaendert.
- Setup-Screen klar benannt:
  - Header von `Setup` auf `Milestone Setup` geaendert.
- Setup-Flow und Triggerlogik unveraendert belassen:
  - `modus_confirmed -> _switch_screen("setup")` bleibt.
  - `Senden` emittiert weiterhin `send_requested`.

## files_changed

- [modus_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/modus_screen.py)
- [setup_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/setup_screen.py)
- [M5-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M5-deploy-output.md)

## proofs

- Syntax-Check:
  - `python3 -m py_compile src/ui/screens/modus_screen.py src/ui/screens/setup_screen.py src/ui/main_window.py` (ok)
- String-/Flow-Check:
  - `rg` bestaetigt `Starte Setup ->` in `modus_screen.py`
  - `rg` bestaetigt `Milestone Setup` in `setup_screen.py`
  - `rg` bestaetigt weiterhin `_on_modus_confirmed -> _switch_screen("setup")`
  - `rg` bestaetigt weiterhin `send_requested.emit(text)` im Setup-Screen

## acceptance_checklist

- [x] AC-M5-01: Explizite Setup-Start-CTA im Modus-Screen.
- [x] AC-M5-02: Setup-Screen als `Milestone Setup` beschriftet.
- [x] AC-M5-03: Wechsel von Modus nach Setup unveraendert funktional.
- [x] AC-M5-04: `Senden`-Triggerpfad unveraendert vorhanden.

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M5-discover-output.md` | immutable |
| apply-output | `docs/decisions/M5-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M5-deploy-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Keine automatisierte visuelle Layout-Pruefung fuer "grosses Output/kleines Input" in verschiedenen Fensterbreiten. | low |

## next_step

M5 Monitor ausfuehren und den Setup-Flow final gegen AC-M5-01..04 abnehmen.
