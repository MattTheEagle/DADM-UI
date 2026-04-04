artifact: deploy-output
milestone: M12
phase: DEPLOY
status: complete
date: 2026-04-01

## input_summary

- Apply-Artefakt: [M12-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M12-apply-output.md)
- Umzusetzende Punkte:
  - aktuelle Milestone-Laufzeit im Analysemodus
  - durchschnittliche Milestone-Laufzeit
  - Erweiterung Analyse-Panel und Analyse-Report

## implementation_summary

- Analyse-UI erweitert:
  - Neue Kennzahlen im Analyse-Panel:
    - `Milestone-Laufzeit`
    - `Ø Milestone`
  - `update_analyze(...)` um beide Werte erweitert.
- MainWindow-Metriklogik erweitert:
  - Neuer `QElapsedTimer` fuer Milestone-Laufzeit.
  - Neue Metrikliste `milestone_times` fuer abgeschlossene Milestones.
  - Milestone-Timerstart bei Eintritt in `DISCOVER` (ausser Resume aus `AWAITING_HUMAN`).
  - Finalisierung pro Milestone ueber `_finalize_current_milestone_metrics()` mit Guard gegen Doppelerfassung.
- Abschlussverdrahtung:
  - Finalisierung bei Milestone-Abschluss in `MONITOR` integriert:
    - bei Projektabschluss
    - vor Wechsel zum naechsten Milestone
- Live-Anzeige und Report:
  - `_update_analyze_display()` liefert zusaetzlich `milestone_time` und `avg_milestone`.
  - `_write_analyse_report()` enthaelt jetzt:
    - `Aktuelle Milestone-Laufzeit`
    - `Ø Milestone`
- Resetpfade aktualisiert:
  - Analyse-Reset (`_on_plan_approved`, `_on_abort`) setzt Milestone-Metrikstrukturen konsistent zurueck.

## files_changed

- [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
- [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
- [M12-deploy-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M12-deploy-output.md)

## proofs

- Syntax:
  - `python3 -m py_compile src/ui/main_window.py src/ui/screens/auto_run_screen.py src/state_machine.py src/bridge/prompt_builder.py` (ok)
- Verdrahtungsnachweis:
  - `rg` Treffer fuer:
    - `Milestone-Laufzeit`
    - `Ø Milestone`
    - `_milestone_timer`
    - `milestone_times`
    - `_finalize_current_milestone_metrics`
- Methodenpfadtest (offscreen Qt):
  - `started=True` nach Discover-Eintritt
  - `active_id_ok=True`
  - `len_once=1`, `len_after_dup=1` (Doppelfinalisierung verhindert)
  - `avg=0s` (mit sehr kurzer Testlaufzeit)

## acceptance_checklist

- [x] AC-M12-01: Metrik-Erfassung fuer aktuelle Milestone-Laufzeit implementiert.
- [x] AC-M12-02: Durchschnittliche Milestone-Laufzeit implementiert.
- [x] AC-M12-03: Analysemodus-Anzeige um beide Milestone-Kennzahlen erweitert.
- [x] AC-M12-04: Kennzahlen aktualisieren waehrend Laufzeit nachvollziehbar.
- [x] AC-M12-05: Kennzahlen bleiben durch zentrale MainWindow-Haltung bei Screenwechseln konsistent.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Bei abruptem Abort wird laufender, nicht finalisierter Milestone nicht in `Ø Milestone` aufgenommen (beabsichtigtes Verhalten). | low |
| R2 | Tokenmetrik bleibt semantisch vom Runner-Output-Format abhaengig (unveraendert zu Vorstand). | low |

## next_step

`M12 monitor` starten und End-to-End im Analysemodus gegen reale Milestone-Uebergaenge validieren.
