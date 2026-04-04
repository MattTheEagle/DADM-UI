artifact: discover-output
milestone: M12
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- M12-Definition aus [MILESTONE_PLAN_V2.md](/home/matt/Coding/DADM-UI/docs/decisions/MILESTONE_PLAN_V2.md)
- Vorphase: [M11-monitor-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M11-monitor-output.md)
- Gepruefter Ist-Code:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)

## Current-State Summary

- Bereits umgesetzt:
  - Analysemodus blendet ein Analyse-Panel ein (`set_work_mode(... Analyse ...)`).
  - Laufende Kennzahlen werden per `QTimer` sekündlich aktualisiert.
  - Vorhandene Kennzahlen:
    - Gesamtlaufzeit
    - aktuelle Phasenlaufzeit
    - Tokenverbrauch (aus Runner-Output geparst)
    - Human-Decision Count
    - Rework Count
    - Durchschnittsdauer je Phase (Discover/Apply/Deploy/Monitor) und gesamt je Phase
  - Analyse-Report wird bei Abschluss/Abort geschrieben.
- Nicht umgesetzt (M12-Gap):
  - aktuelle Milestone-Laufzeit fehlt
  - Durchschnittliche Milestone-Laufzeit fehlt
  - Anzeige/Report enthalten diese beiden Milestone-Kennzahlen nicht

## Inventory

| # | Name | Description | Location | Status |
|---|---|---|---|---|
| I1 | Analyse Panel | UI-Container mit Kennzahlen-Labels | `src/ui/screens/auto_run_screen.py` | present |
| I2 | Live-Metrikupdate | Sekündliche Aktualisierung via `_live_timer` | `src/ui/main_window.py` | present |
| I3 | Zeitbasis gesamt/phase | `_total_timer`, `_phase_timer` inkl. Formatierung | `src/ui/main_window.py` | present |
| I4 | Phase-Durchschnitte | Listen je Phase + `_avg_time_str(...)` | `src/ui/main_window.py` | present |
| I5 | Token-Erfassung | `_parse_token_line(...)` aus Runner-Ausgabe | `src/ui/main_window.py` | present |
| I6 | Analyse-Report | Persistenz in `docs/decisions/analyse-report-*.md` | `src/ui/main_window.py` | present |
| I7 | Milestone-Timer | Eigener Timer fuer aktuelle Milestone-Laufzeit | n/a | missing |
| I8 | Milestone-Average | Aggregation abgeschlossener Milestone-Dauern | n/a | missing |

## Gap Against M12 Acceptance Criteria

- AC1: "Alle Kennzahlen aktualisieren sich waehrend der Laufzeit nachvollziehbar."
  - teil-erfuellt: Alle vorhandenen Kennzahlen aktualisieren live.
  - offen: Milestone-Laufzeit und Ø Milestone fehlen komplett.
- AC2: "Kennzahlen bleiben zwischen Screenwechseln konsistent."
  - voraussichtlich erfuellt fuer vorhandene Kennzahlen (zentral in MainWindow gehalten).
  - fuer fehlende Milestone-Kennzahlen aktuell nicht pruefbar.

## Risks and Assumptions

| # | Description | Severity | Blocking |
|---|---|---|---|
| R1 | Milestone-Start/-Ende ist semantisch nicht explizit als Timergrenze modelliert; falscher Startpunkt verfremdet Werte. | medium | yes |
| R2 | Tokenwert wird als "letzter geparster Wert" statt strikt kumulativ gefuehrt; je Runner-Output kann das zu inkonsistenter Interpretation fuehren. | medium | no |
| R3 | Bei Retry/Rework muss klar sein, ob Zeit in aktuelle Milestone-Laufzeit und Ø Milestone einfliesst (empfohlen: ja). | low | no |

## Open Questions

| # | Question | Priority | Owner |
|---|---|---|---|
| Q1 | Startpunkt Milestone-Laufzeit: bei Eintritt `DISCOVER` des Milestones (empfohlen) oder bereits bei Planfreigabe? | important | human |
| Q2 | Endpunkt Milestone-Laufzeit: bei erfolgreicher Monitor-Bestaetigung/Auto-Advance des Milestones? | important | human |
| Q3 | Sollen Milestone-Metriken nur in Analyse sichtbar sein (wie restliches Panel) oder auch in anderen Modi angezeigt werden? | nice-to-have | human |

## Next Step

In `M12 apply` die Berechnungs- und UI-Strategie verbindlich festlegen:
- Einfuehrung `current_milestone_time`
- Einfuehrung `avg_milestone_time`
- klare Timergrenzen an Milestone-Uebergaengen (inkl. naechster Milestone und Projektabschluss)
- Erweiterung Analyse-Panel + Analyse-Report um beide Kennzahlen.
