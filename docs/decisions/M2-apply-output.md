artifact: apply-output
milestone: M2
phase: APPLY
status: complete
date: 2026-04-01

## Input Summary

- Discover-Output: [M2-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M2-discover-output.md)
- Human-Entscheidung zu Q1: Option `1` (Runtime-Kopie aus Start-Flow entfernen)
- M2-Ziel aus Plan: Startscreen-Guard + kontrollierter Wechsel auf Modus ohne Setup-Kopiervorgaenge

## Solution Design

### Zielregel fuer M2

- Der Start-Flow darf nur:
  - Projektpfad aus Signal uebernehmen
  - auf `modus` wechseln
- Der Start-Flow darf nicht:
  - Runtime-Dateien kopieren
  - Dateisystem-Fehlerdialogs fuer Runtime-Kopien anzeigen

### Konkrete Modul-Aenderung

- Datei: `src/ui/main_window.py`
- Funktion: `_on_project_started(path: str)`
- Design:
  - entferne Aufruf von `_copy_runtime_assets()`
  - entferne den zugehoerigen Fehlerdialogzweig (`QMessageBox.critical`)
  - behalte `self._project_path = Path(path)` und `self._switch_screen("modus")`

### Auswirkungen und Grenzen

- `start_screen.py` bleibt unveraendert:
  - Button-Guard ist bereits korrekt.
  - Hint-Text ist bereits korrekt.
- `_copy_runtime_assets()` bleibt als Hilfsfunktion im Code bestehen, wird in M2 aber nicht im Start-Flow genutzt.
- Kein Umbau anderer Phasen oder Setup-Screens in M2.

## Acceptance Criteria

AC-M2-01: `Starte Projekt` bleibt deaktiviert, bis ein gueltiger Ordner gewaehlt wurde.
AC-M2-02: Bei Klick auf `Starte Projekt` erfolgt direkter Wechsel zu `modus`, ohne Runtime-Kopierversuch.
AC-M2-03: Keine Runtime-Copy-Fehlerdialoge werden im Start-Flow ausgeloest.

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Wenn spaeter kein alternativer Kopierzeitpunkt eingefuehrt wird, kann Setup ohne erwartete Runtime-Dateien starten. | `medium` | yes |
| R2 | Bestehende `_copy_runtime_assets()`-Funktion bleibt ungenutzt und kann als technischer Schuldenpunkt bestehen bleiben. | `low` | no |

## Open TBDs

| # | TBD | Priority | Owner |
|---|---|---|---|
| T1 | In welchem Milestone und Trigger wird die Runtime-Kopie final ausgefuehrt (z. B. M6 oder Setup-Bestaetigung)? | blocking | human |

## Next Step

In `M2 Deploy` nur den Start-Handler auf den reinen Guard+Navigation-Flow reduzieren und danach in `M2 Monitor` gegen AC-M2-01..03 validieren.
