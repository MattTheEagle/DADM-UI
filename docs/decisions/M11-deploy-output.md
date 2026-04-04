artifact: deploy-output
milestone: M11
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M11-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M11-apply-output.md)
- Umzusetzende Punkte:
  - Live-Refresh fuer Doku
  - Ruecknavigation zur aktuell laufenden Phase

## implementation_summary

- Live-Refresh umgesetzt:
  - Neuer Laufpuffer `self._live_phase_output_text` in MainWindow.
  - Stream-Output laeuft ueber `_on_phase_output_line(...)` statt direkter UI-Verbindung.
  - Bei geoeffneter Doku werden Updates fuer die aktuelle Phase live in `DokuScreen` gespiegelt.
  - Nach finalem `_save_phase_output(...)` wird Doku ebenfalls aktualisiert, falls sichtbar.
- Ruecknavigation umgestellt:
  - `_on_back_from_doku()` nutzt jetzt aktuellen State (`self._sm.state`) und `_STATE_TO_SCREEN`.
  - Rueckkehr erfolgt damit zur aktuell laufenden Workflow-Phase statt historischer `_pre_doku_screen` Referenz.
- Kompatibilitaet:
  - Event-Vertrag bleibt unveraendert (keine neuen Events/Payloads).

## files_changed

- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [M11-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M11-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/ui/main_window.py src/ui/screens/doku_screen.py src/ui/screens/auto_run_screen.py src/state_machine.py src/bridge/prompt_builder.py` (ok)
- Verdrahtungsnachweis:
  - `rg` bestaetigt neue Methoden/Felder: `_live_phase_output_text`, `_on_phase_output_line`, `_refresh_doku_if_visible`.
  - `rg` bestaetigt statebasierte Ruecknavigation in `_on_back_from_doku`.
- Methodenpfad-Test:
  - Live-Puffer baut korrekte Ausgabe (`line1\nline2`).
  - Doku-Live-Refresh wird bei jedem Output-Chunk aufgerufen.
  - Ruecknavigation aus Doku bei State `DEPLOY` fuehrt zu `auto-run`.

## acceptance_checklist

- [x] AC-M11-01: Doku zeigt vier Phasenfelder weiterhin korrekt im 2x2-Layout.
- [x] AC-M11-02: Ruecknavigation geht zur aktuell laufenden Phase (statebasiert).
- [x] AC-M11-03: Doku-Datenbindung je Phase ist aktiv und wird live aktualisiert.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Sehr haeufige Live-Updates koennen bei langen Outputs zu erhoehter UI-Update-Last fuehren. | low |
| R2 | Fuer States ohne direktes Screen-Mapping bleibt Fallback `setup`; sollte bei kuenftigen neuen States beobachtet werden. | low |

## next_step

M11 Monitor: UI-naher Durchlauf zur finalen Bestaetigung von Live-Refresh waehrend geoeffneter Doku und statebasierter Ruecknavigation in realen Runner-Situationen.
