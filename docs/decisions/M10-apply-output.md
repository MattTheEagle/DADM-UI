artifact: apply-output
milestone: M10
phase: APPLY
status: complete
date: 2026-04-01

## input_summary

- Discover-Artefakt: [M10-discover-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M10-discover-output.md)
- Prozessregel: In APPLY keine Produktiv-Codeaenderungen.

## decisions

- D1 (UI-Textkonsistenz): `Abschicken` wird in `Senden` umbenannt.
- D2 (Statuslabel): Top-Bar-Label wird von `State:` auf `Status:` umgestellt.
- D3 (Testabdeckung): Es wird ein expliziter UI-E2E-Testfall fuer `Zeige Doku` waehrend laufender Phase definiert.

## solution_design

### SD1 - Aktuelle-Phase UI-Texte vereinheitlichen

- Ziel:
  - Bedienoberflaeche sprachlich konsistent zur Spezifikation und zu anderen Screens.
- Geplante Anpassung in DEPLOY:
  - `AutoRunScreen` Submit-Button Text: `Abschicken` -> `Senden`.

### SD2 - State-Label sprachlich konsistent machen

- Ziel:
  - Laufender Zustand klar und deutschsprachig sichtbar halten.
- Geplante Anpassung in DEPLOY:
  - `MainWindow._update_state_label`: Prefix `State:` -> `Status:`.
  - Keine Aenderung am technischen Zustandstext (`DISCOVER/APPLY/...`).

### SD3 - E2E-Testfall fuer Doku-Wechsel unter Last

- Ziel:
  - Nachweis, dass `Zeige Doku` und Ruecknavigation auch waehrend aktiver Runner-Ausgabe stabil sind.
- Geplanter Testfall (manuell, reproduzierbar):
  1. Workflow in `Aktuelle Phase` starten und laufende Ausgabe erzeugen.
  2. Waehrend Ausgabe `Dokumentation` klicken.
  3. Pruefen: Doku-Screen oeffnet, Inhalte fuer bekannte Phasen sind sichtbar.
  4. `Zurueck zum Workflow` klicken.
  5. Pruefen: Rueckkehr auf vorherigen Screen ohne Statusverlust, laufende Ausgabe bleibt konsistent.

## deployment_plan

1. UI-Text `Abschicken` -> `Senden` in `auto_run_screen.py`.
2. Statusprefix `State:` -> `Status:` in `main_window.py`.
3. M10-Deploy-Nachweis via kurzer UI-Verifikation + py_compile.

## acceptance_checklist

- [x] AC-M10-APPLY-01: Konkrete Loesung fuer UI-Textkonsistenz definiert.
- [x] AC-M10-APPLY-02: Konkrete Loesung fuer Statuslabel definiert.
- [x] AC-M10-APPLY-03: Expliziter E2E-Testfall fuer Doku-Wechsel spezifiziert.
- [x] AC-M10-APPLY-04: Keine Codeaenderung in APPLY-Phase durchgefuehrt.

## risks_and_assumptions

| # | Description | Severity |
|---|---|---|
| R1 | Sprachliche Labels aendern ggf. bestehende Screenshot-/Dokumentationsbelege. | low |
| R2 | Ohne automatisierten UI-Test bleibt E2E-Verifikation zunaechst manuell. | low |

## files_touched

- [M10-apply-output.md](/home/matt/Coding/DADM-UI/docs/decisions/M10-apply-output.md)

## next_step

M10 Deploy starten und die spezifizierten UI-Textanpassungen umsetzen sowie den Doku-Wechsel manuell verifizieren.
