artifact: apply-output
milestone: M11
phase: APPLY
status: complete
date: 2026-04-01

## input_summary

- Discover-Artefakt: [M11-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M11-discover-output.md)
- Human-Entscheidungen:
  - Q1: Doku soll Live Refresh erhalten.
  - Q2: Ruecknavigation soll zur aktuell laufenden Phase gehen (nicht zum zuvor gespeicherten Screen).
- Prozessregel: In APPLY keine Produktiv-Codeaenderungen.

## decisions

- D1: Live-Refresh fuer Doku aktivieren.
- D2: Ruecknavigation auf aktuelle Workflow-Phase umstellen.

## solution_design

### SD1 - Live Refresh in Doku

- Ziel:
  - Doku-Felder sollen waehrend geoeffneter Doku laufende Phasenupdates nachziehen.
- Vorgehen (DEPLOY):
  - In `MainWindow` einen dedizierten Refresh-Pfad einfuehren, der bei neuen Phase-Outputs direkt `DokuScreen.set_phase_data(...)` aktualisiert, falls Doku gerade aktiv ist.
  - Triggerpunkte:
    - nach `_save_phase_output(...)`
    - optional bei linearem Output-Append (wenn gewuenscht), minimal aber bei finalisiertem Phase-Output.
- Vertragsgrenze:
  - Keine Aenderung am Event-Vertrag (M7), nur UI-Datenbindung.

### SD2 - Ruecknavigation zur aktuell laufenden Phase

- Ziel:
  - `Zurueck zum Workflow` soll nicht zum historischen Screen, sondern zum aktuellen State-Routing fuehren.
- Vorgehen (DEPLOY):
  - `_on_back_from_doku` nicht mehr ueber `_pre_doku_screen`, sondern ueber aktuellem `StateMachine.state` und `_STATE_TO_SCREEN` aufloesen.
  - Falls State kein Screen-Mapping hat, Fallback auf `auto-run` oder `start` je nach State-Kontext.
- Nebeneffekt:
  - `_pre_doku_screen` kann entfallen oder nur noch als Legacy-Fallback bestehen.

### SD3 - Testplan M11

- Ziel:
  - Nachweis fuer beide Entscheidungen.
- Geplante Verifikation (DEPLOY/MONITOR):
  1. Doku waehrend laufender Phase oeffnen, dann neuen Phase-Output erzeugen.
  2. Pruefen: entsprechendes Doku-Feld aktualisiert sich ohne erneutes Oeffnen.
  3. Waerend Doku offen Phasewechsel ausloesen.
  4. `Zurueck zum Workflow` klicken.
  5. Pruefen: Landung in aktuell laufender Phase (nicht historischer Screen).

## deployment_plan

1. Doku-Live-Refresh-Hook in MainWindow-Datenfluss einfuegen.
2. Ruecknavigation von `_pre_doku_screen` auf statebasierte Zielfindung umstellen.
3. py_compile + manuelle UI-Verifikation nach Testplan.

## acceptance_checklist

- [x] AC-M11-APPLY-01: Live-Refresh-Design klar definiert.
- [x] AC-M11-APPLY-02: Ruecknavigation-zur-aktuellen-Phase Design klar definiert.
- [x] AC-M11-APPLY-03: Konkreter Testplan fuer Deploy/Monitor spezifiziert.
- [x] AC-M11-APPLY-04: Keine Codeaenderung in APPLY-Phase durchgefuehrt.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Haeufige Live-Refresh-Updates koennen bei sehr grossen Outputs zu UI-Flackern fuehren. | low |
| R2 | Statebasierte Ruecknavigation benoetigt robustes Fallback fuer Sonderzustaende (`SETUP`, `PLAN_REVIEW`). | low |

## files_touched

- [M11-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M11-apply-output.md)

## next_step

M11 Deploy starten und die beschriebene Live-Refresh- und Ruecknavigationslogik implementieren.
