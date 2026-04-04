artifact: apply-output
milestone: M9
phase: APPLY
status: complete
date: 2026-04-01

## input_summary

- Discover-Artefakt: [M9-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M9-discover-output.md)
- Human-Entscheidung: Blocking-Risiken mit empfohlenen Loesungen in M9 Apply einarbeiten.
- Wichtiger Prozesshinweis: In APPLY keine Produktiv-Codeaenderungen.

## solution_design

### SD1 - Human-Decision Stop von String-Matching auf strukturierten Marker umstellen (R1)

- Ziel:
  - Fragile Textsuche ersetzen durch deterministischen, maschinenlesbaren Stop-Trigger.
- Vertragsvorschlag:
  - Primärmarker im Output: `EVENT:HUMAN_DECISION_REQUIRED`
  - Optionaler Kontextblock direkt danach in JSON:
    - `reason` (string)
    - `options` (array)
    - `recommended` (string)
- Parser-Regeln:
  - Trigger gilt als erkannt nur bei Marker-Match.
  - JSON-Block ist optional; bei Parse-Fehler bleibt Trigger trotzdem wirksam.
  - Legacy-Fallback (optional): bestehende String-Patterns nur als Übergangspfad mit Warnhinweis.
- Betroffene Stellen (für DEPLOY):
  - `main_window._output_has_human_decision_trigger` -> Marker-/Payload-parser.
  - Prompt-/Output-Vertrag für Agents ergänzen, damit Marker konsistent geliefert wird.

### SD2 - run_id Guard gegen spaete/duplizierte Runner-Callbacks (R2)

- Ziel:
  - Race-Conditions und stale callbacks sicher entschärfen.
- Vertragsvorschlag:
  - Bei jedem `_start_phase(...)`: neue `run_id` erzeugen und als aktive Run-ID setzen.
  - `finished`-Callback bekommt die `run_id` im Closure.
  - `_on_runner_finished(...)` verarbeitet nur, wenn `callback_run_id == active_run_id`.
  - Bei mismatch: Event ignorieren und optional debug-log.
- Erweiterte Sicherheitsregeln:
  - Optional zusätzlich `active_phase` mitprüfen.
  - Bei Runner-Neustart alte Signal-Verbindungen konsequent trennen (bereits teilweise vorhanden).
- Betroffene Stellen (für DEPLOY):
  - `main_window._start_phase`
  - `main_window._on_runner_finished`
  - ggf. Setup-/Plan-runner callbacks analog absichern.

### SD3 - Verhalten von User-Submit in Auto/Analyse klarstellen (R3, non-blocking)

- Ziel:
  - Erwartungsmanagement und konsistentes UX-Verhalten.
- Option A (empfohlen):
  - `submit_requested` in Auto/Analyse deaktivieren, außer bei `AWAITING_HUMAN`.
- Option B:
  - Eingabe erlauben, aber klar als "Notiz ohne Steuerwirkung" labeln.
- Betroffene Stellen (für DEPLOY):
  - `auto_run_screen.configure_phase_controls`
  - `main_window._on_working_submit`

## deployment_plan

1. `run_id`-Guard implementieren (kritischster Stabilitaetsgewinn).
2. Strukturierter HD-Marker + Parser und optional Legacy-Fallback umsetzen.
3. User-Submit-Verhalten in Auto/Analyse finalisieren (Option A oder B).
4. Tests/Belege:
   - stale callback wird ignoriert.
   - Marker triggert HD-Stop deterministisch.
   - kein ungewolltes Doppel-Advance.

## acceptance_checklist

- [x] AC-M9-APPLY-01: Konkrete Loesung fuer R1 (strukturierter HD-Stop) definiert.
- [x] AC-M9-APPLY-02: Konkrete Loesung fuer R2 (`run_id`-Guard) definiert.
- [x] AC-M9-APPLY-03: Umsetzungsreihenfolge und betroffene Module benannt.
- [x] AC-M9-APPLY-04: Keine Codeaenderung in APPLY-Phase durchgefuehrt.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Marker-Vertrag muss von allen genutzten Agents konsistent eingehalten werden. | medium |
| R2 | Bei nicht sauberer Run-ID-Durchreichung kann es weiterhin zu ignored-valid-events oder false-positives kommen. | medium |
| R3 | Legacy-Fallback verlaengert Uebergangszeit und kann doppelte Erkennungspfade mit sich bringen. | low |

## files_touched

- [M9-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M9-apply-output.md)

## next_step

M9 Deploy starten und die spezifizierten Loesungen (run_id + strukturierter HD-Marker) im Code umsetzen, inklusive Verifikationsbelegen.
