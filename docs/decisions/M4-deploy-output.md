artifact: deploy-output
milestone: M4
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M4-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M4-apply-output.md)
- Ziel: `Beende Workflow` auf allen Nicht-Start-Screens konsistent bereitstellen

## implementation_summary

- `Modus`-Screen erweitert:
  - Neues Signal `abort_requested`.
  - Header enthaelt nun `Beende Workflow`.
  - Button emit-t `abort_requested`.
- `Dokumentation`-Screen erweitert:
  - Neues Signal `abort_requested`.
  - Header enthaelt jetzt `Zurueck zum Workflow` und `Beende Workflow`.
  - `Zurueck` und `Abort` getrennt verdrahtet.
- MainWindow-Wiring erweitert:
  - `modus_screen.abort_requested -> _on_abort`
  - `doku_screen.abort_requested -> _on_abort`

## files_changed

- [modus_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/modus_screen.py)
- [doku_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/doku_screen.py)
- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [M4-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M4-deploy-output.md)

## proofs

- Syntax-Check:
  - `python3 -m py_compile src/ui/screens/modus_screen.py src/ui/screens/doku_screen.py src/ui/main_window.py` (ok)
- Wiring-Check:
  - `rg` bestaetigt `abort_requested.connect(self._on_abort)` fuer Modus, Setup, Milestones, Doku, Working in `main_window.py`
- UI-Check per Source:
  - `modus_screen.py` enthaelt Header mit `Beende Workflow`
  - `doku_screen.py` enthaelt Header mit `Zurueck zum Workflow` und `Beende Workflow`

## acceptance_checklist

- [x] AC-M4-01: `Beende Workflow` auf `Modus`, `Setup`, `Setup - Milestones`, `Aktuelle Phase`, `Dokumentation`.
- [x] AC-M4-02: Nicht-Start-Screens sind zentral an `_on_abort` angebunden.
- [x] AC-M4-03: `Dokumentation` behaelt `Zurueck zum Workflow` ohne Regression.

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M4-discover-output.md` | immutable |
| apply-output | `docs/decisions/M4-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M4-deploy-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | UI-E2E-Interaktion (echter Klickpfad) wurde nicht automatisiert ausgefuehrt, nur statisch verifiziert. | low |

## next_step

M4 Monitor ausfuehren und die End-to-End-Navigation (`Abort` von jedem Nicht-Start-Screen auf `start`) final bestaetigen.
