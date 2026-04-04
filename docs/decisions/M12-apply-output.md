artifact: apply-output
milestone: M12
phase: APPLY
status: complete
date: 2026-04-01

## input_summary

- Discover-Artefakt: [M12-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M12-discover-output.md)
- M12-Ziel aus Plan: Analysemodus um fehlende Milestone-Kennzahlen vervollstaendigen.
- Prozessregel: In APPLY keine Produktiv-Codeaenderungen.

## decisions

- D1: Milestone-Laufzeit wird bei Eintritt in `DISCOVER` des jeweiligen Milestones gestartet.
- D2: Milestone-Laufzeit endet bei Abschluss von `MONITOR` des jeweiligen Milestones (vor Wechsel zum naechsten Milestone bzw. vor `COMPLETED`).
- D3: Rework-/Retry-Zeiten zaehlen zur Milestone-Laufzeit (vollstaendige Durchlaufzeit).
- D4: Neue Kennzahlen nur im Analysemodus anzeigen (konsistent zum bestehenden Analyse-Panel).
- D5: Analyse-Report wird um `Aktuelle Milestone-Laufzeit` und `Ø Milestone` erweitert.

## solution_design

### SD1 - Metrikmodell erweitern

- In `MainWindow`:
  - `QElapsedTimer` fuer aktuelle Milestone-Laufzeit einfuehren.
  - Metrikliste fuer abgeschlossene Milestones einfuehren (`milestone_times`).
- Bestehende Kennzahlen bleiben unveraendert.

### SD2 - Timergrenzen fest verdrahten

- Start:
  - Beim Statewechsel auf `DISCOVER` den Milestone-Timer starten, falls nicht bereits aktiv.
- Stop + persist:
  - Beim Abschluss von `MONITOR` die verstrichene Milestone-Zeit in `milestone_times` uebernehmen.
  - Danach fuer den naechsten Milestone neu starten (bei erneutem `DISCOVER`) bzw. bei Projektende nicht neu starten.
- Guard:
  - Sicherstellen, dass pro Milestone nur ein Abschlusswert geschrieben wird.

### SD3 - Analyse-Panel erweitern

- `AutoRunScreen` Analysepanel um zwei Felder erweitern:
  - `Milestone-Laufzeit` (aktuell)
  - `Ø Milestone` (abgeschlossene Milestones)
- `update_analyze(...)` Signatur entsprechend erweitern.

### SD4 - Live-Update und Konsistenz

- `_update_analyze_display()` liefert zusaetzlich:
  - aktuelle Milestone-Laufzeit aus Milestone-Timer
  - Ø Milestone aus `milestone_times`
- Speicherung in `MainWindow` bleibt zentral; damit bleibt Konsistenz bei Screenwechseln gewahrt.

### SD5 - Analyse-Report erweitern

- `_write_analyse_report()` um neue Punkte erweitern:
  - `Aktuelle Milestone-Laufzeit`
  - `Ø Milestone`

## deployment_plan

1. `MainWindow` um Milestone-Timer + Aggregation erweitern.
2. Metrikberechnung und Live-Update um Milestone-Kennzahlen erweitern.
3. `AutoRunScreen` Analysepanel + `update_analyze(...)` um zwei Kennzahlen erweitern.
4. Analyse-Report um zwei Kennzahlen erweitern.
5. Verifikation:
   - `py_compile` fuer geaenderte Python-Dateien
   - Methodenpfadtest fuer Timerstart/-stopp und Durchschnittsbildung
   - kurzer Analysemodus-Lauf fuer Sichtbarkeit/Update im Panel.

## acceptance_checklist

- [x] AC-M12-APPLY-01: Timergrenzen fuer Milestone-Laufzeit eindeutig definiert.
- [x] AC-M12-APPLY-02: Datenmodell fuer aktuelle und durchschnittliche Milestone-Zeit definiert.
- [x] AC-M12-APPLY-03: UI- und Report-Erweiterung fuer beide Kennzahlen spezifiziert.
- [x] AC-M12-APPLY-04: Verifikationsplan fuer Deploy/Monitor vorhanden.
- [x] AC-M12-APPLY-05: Keine Codeaenderung in APPLY-Phase durchgefuehrt.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Bei atypischen Flows (Abort mitten im Milestone) muss klar bleiben, ob unvollstaendige Milestones in Ø einfliessen (Design: nein). | medium |
| R2 | Doppelte Abschlusslogik in `MONITOR` koennte ohne Guard doppelte Milestonewerte erzeugen. | medium |
| R3 | Zukuenftige neue States erfordern ggf. Anpassung der Timergrenzen. | low |

## files_touched

- [M12-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M12-apply-output.md)

## next_step

`M12 deploy` starten und die spezifizierten Milestone-Metriken implementieren.
