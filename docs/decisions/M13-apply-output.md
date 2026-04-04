artifact: apply-output
milestone: M13
phase: APPLY
status: complete
date: 2026-04-01

## input_summary

- Discover-Artefakt: [M13-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M13-discover-output.md)
- Findings:
  - F1 (high, blocking): Setup-Confirm trotz Runner-Fehler moeglich
  - F2 (medium): Dead Code `_pre_doku_screen`
  - F3 (medium): Tokenmetrik semantisch unscharf
  - F4 (low): Doppelcode Runner-Start
  - F5 (low): Zugriff auf private StateMachine-Interna
- Prozessregel: In APPLY keine Produktiv-Codeaenderungen.

## decisions

- D1 (must): F1 wird in M13-Deploy zwingend behoben.
- D2 (must): F2 wird in M13-Deploy bereinigt (Entfernung von `_pre_doku_screen` inkl. verbliebener Zuweisungen).
- D3 (must): F3 wird semantisch klar gemacht durch Umbenennung auf Snapshot-Semantik statt implizitem "Gesamtverbrauch".
- D4 (should): F4 wird in M13-Deploy durch gemeinsamen Runner-Start-Helper reduziert, sofern ohne Verhaltensaenderung moeglich.
- D5 (should): F5 wird ueber oeffentlichen Getter in `StateMachine` entkoppelt; direkte `_has_more_milestones`-Zugriffe werden ersetzt.

## solution_design

### SD1 - Blocking Bug F1 (Setup-Fehlerpfad)

- Ziel:
  - `Setup bestaetigen` nur bei erfolgreichem Setup-Run.
- Design:
  - `_on_setup_runner_finished(exit_code)` auswerten:
    - `exit_code == 0`: `enable_confirm()`
    - `exit_code != 0`: Confirm disabled lassen, klare Fehlermeldung in Setup-Output schreiben.
  - Optional: `SetupScreen` um `set_error(msg)` erweitern, falls UI-seitig differenzierte Fehleranzeige gewuenscht.

### SD2 - Dead Code F2 entfernen

- Ziel:
  - Nicht verwendete Navigationshistorie entfernen.
- Design:
  - Feld `_pre_doku_screen` entfernen.
  - Zuweisung in `_on_doku_requested()` entfernen.
  - Verhalten bleibt state-basiert unveraendert.

### SD3 - Tokenmetrik F3 klarstellen

- Ziel:
  - Keine irrefuehrende Kennzahlbezeichnung.
- Design-Variante A (bevorzugt fuer M13):
  - Semantik explizit als Snapshot:
    - Metrik-Key `tokens_latest`
    - UI-Label z. B. `Tokens (letzter Stand)`
    - Analyse-Report entsprechend benennen.
- Design-Variante B (nicht M13-prio):
  - echte kumulative Aggregation ueber differenzielle CLI-Werte (aufwendiger/fehleranfaelliger je CLI-Format).

### SD4 - Doppelcode F4 reduzieren

- Ziel:
  - Runner-Startlogik zentralisieren.
- Design:
  - Helper-Methode (z. B. `_start_ai_run(prompt, phase_name, parse_tokens=False)`), genutzt von `_start_phase` und `_start_rework`.
  - Verhalten identisch halten (Signalanschluesse, Run-ID, Running-State, Analyse-Hook).

### SD5 - Entkopplung F5

- Ziel:
  - Keine UI-Abhaengigkeit auf private StateMachine-Felder.
- Design:
  - `StateMachine.has_more_milestones` Property (read-only) einfuehren.
  - Aufrufer in `MainWindow` auf Property umstellen.

## deployment_scope

- verpflichtend (M13 deploy):
  - F1, F2, F3
- optional bei ausreichend Zeit ohne Risiko:
  - F4, F5

## deployment_plan

1. F1 fixen und Setup-Fehlerpfad mit negativen Exit-Codes absichern.
2. F2 entfernen (Feld + Zuweisungen).
3. F3 umbenennen/texte anpassen (MainWindow + Analysepanel + Report).
4. Optional F4/F5 refactor (ohne Verhaltensaenderung).
5. Verifikation:
   - `py_compile` fuer geaenderte Dateien
   - Methodenpfadtest fuer Setup-Fehlerfall
   - Checks fuer neue Token-Bezeichnungen in UI/Report.

## acceptance_checklist

- [x] AC-M13-APPLY-01: Verbindliche Priorisierung (must/should) je Finding definiert.
- [x] AC-M13-APPLY-02: Loesungsdesign fuer F1..F3 eindeutig.
- [x] AC-M13-APPLY-03: Deploy-Scope gegen Scope-Creep abgesichert.
- [x] AC-M13-APPLY-04: Verifikationsplan fuer Deploy/Monitor vorhanden.
- [x] AC-M13-APPLY-05: Keine Codeaenderung in APPLY-Phase durchgefuehrt.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | F4-Refactor kann unbeabsichtigt Runner-Verhalten veraendern, wenn Signal-Reihenfolge nicht identisch bleibt. | medium |
| R2 | Token-Snapshot-Umbenennung kann bestehende Erwartung "Gesamtverbrauch" im UI irritieren; Label muss explizit sein. | low |
| R3 | Erweiterung `StateMachine` API (F5) erfordert konsistente Umstellung aller Aufrufer. | low |

## files_touched

- [M13-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M13-apply-output.md)

## next_step

`M13 deploy` starten und die Must-Fixes (F1/F2/F3) implementieren; F4/F5 nur wenn risikofrei innerhalb des Milestones.
