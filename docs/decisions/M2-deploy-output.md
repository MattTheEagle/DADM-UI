artifact: deploy-output
milestone: M2
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M2-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M2-apply-output.md)
- Verbindliche Entscheidung: Option `1` (Start-Flow ohne Runtime-Kopie)

## implementation_summary

- Start-Handler auf M2-Ziel reduziert:
  - `_on_project_started()` uebernimmt nur Projektpfad und wechselt direkt auf `modus`.
  - Aufruf von `_copy_runtime_assets()` aus dem Start-Flow entfernt.
  - Fehlerdialog fuer Runtime-Kopie im Start-Flow entfernt.
- Startscreen-Guard unveraendert beibehalten:
  - `Starte Projekt` bleibt initial deaktiviert.
  - Aktivierung erfolgt erst nach gueltiger Ordnerauswahl.

## files_changed

- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [M2-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M2-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/ui/main_window.py src/ui/screens/start_screen.py` (ok)
- Start-Flow-Verifikation:
  - `rg` zeigt in `_on_project_started` keinen `_copy_runtime_assets()`-Aufruf mehr.
  - `_on_project_started` ist jetzt:
    - `self._project_path = Path(path)`
    - `self._switch_screen("modus")`
- Startscreen-Guard-Verifikation:
  - `start_screen.py` enthaelt weiterhin:
    - `_start_btn.setEnabled(False)` (initial)
    - `_start_btn.setEnabled(True)` nach Ordnerwahl
    - `project_started.emit(self._selected_path)` bei Startklick

## acceptance_checklist

- [x] AC-M2-01: `Starte Projekt` bleibt deaktiviert bis gueltige Ordnerwahl.
- [x] AC-M2-02: Bei Startklick erfolgt direkter Wechsel auf `modus` ohne Runtime-Kopierversuch.
- [x] AC-M2-03: Kein Runtime-Copy-Fehlerdialog im Start-Flow.

## artifacts

| artifact | path | retention_class |
|---|---|---|
| discover-output | `docs/decisions/M2-discover-output.md` | immutable |
| apply-output | `docs/decisions/M2-apply-output.md` | immutable |
| deploy-output | `docs/decisions/M2-deploy-output.md` | immutable |

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Runtime-Kopie ist nun nicht mehr Teil des Projektstarts; spaetere Initialisierung muss in M6 verbindlich umgesetzt werden. | medium |
| R2 | `_copy_runtime_assets()` bleibt vorerst ungenutzt im Code und sollte in spaeterer Phase sauber eingehangen oder entfernt werden. | low |

## next_step

M2 Monitor ausfuehren und bestaetigen, dass der Startscreen-Guard sowie der direkte Wechsel auf den Modus-Screen stabil bleiben.
