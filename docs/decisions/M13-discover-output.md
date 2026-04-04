artifact: discover-output
milestone: M13
phase: DISCOVER
status: complete
date: 2026-04-01

## Input Summary

- User-Auftrag: "Pruefe Code auf Dead Code, double code, Bugs, Flaws etc"
- Gepruefte Bereiche:
  - [main_window.py](/home/matt/Coding/DADM-UI/src/ui/main_window.py)
  - [state_machine.py](/home/matt/Coding/DADM-UI/src/state_machine.py)
  - [prompt_builder.py](/home/matt/Coding/DADM-UI/src/bridge/prompt_builder.py)
  - [cli_runner.py](/home/matt/Coding/DADM-UI/src/bridge/cli_runner.py)
  - [codex_runner.py](/home/matt/Coding/DADM-UI/src/bridge/codex_runner.py)
  - [auto_run_screen.py](/home/matt/Coding/DADM-UI/src/ui/screens/auto_run_screen.py)
  - weitere UI-Screens + [main.py](/home/matt/Coding/DADM-UI/src/main.py)

## Scope and Method

- Statische Codeanalyse (Architektur, Zustandslogik, Eventfluss, UI-Bindings).
- Syntax-/Tooling-Check:
  - `ruff` nicht installiert (kein automatisierter Lintlauf verfuegbar).
- Fokus:
  - Bugs (funktionale Fehlpfade)
  - Dead Code
  - Doppelcode / Wartungsrisiken
  - Designflaws mit operativer Auswirkung

## Findings (priorisiert)

| ID | Severity | Typ | Befund | Evidenz |
|---|---|---|---|---|
| F1 | high | Bug | Setup kann trotz fehlgeschlagenem Runner als "bestaetigbar" enden: `_on_setup_runner_finished` ignoriert `exit_code` und aktiviert immer `Setup bestaetigen`. Bei fehlender CLI emittiert Runner `finished(-1)`, wodurch ein falscher Erfolgszustand entsteht. | [main_window.py:373](/home/matt/Coding/DADM-UI/src/ui/main_window.py:373), [main_window.py:375](/home/matt/Coding/DADM-UI/src/ui/main_window.py:375), [cli_runner.py:27](/home/matt/Coding/DADM-UI/src/bridge/cli_runner.py:27), [cli_runner.py:35](/home/matt/Coding/DADM-UI/src/bridge/cli_runner.py:35), [codex_runner.py:17](/home/matt/Coding/DADM-UI/src/bridge/codex_runner.py:17), [codex_runner.py:24](/home/matt/Coding/DADM-UI/src/bridge/codex_runner.py:24) |
| F2 | medium | Dead Code | `_pre_doku_screen` wird geschrieben, aber nicht mehr fuer Navigation verwendet. Seit state-basierter Ruecknavigation ist das Feld effektiv obsolet. | [main_window.py:114](/home/matt/Coding/DADM-UI/src/ui/main_window.py:114), [main_window.py:462](/home/matt/Coding/DADM-UI/src/ui/main_window.py:462), [main_window.py:476](/home/matt/Coding/DADM-UI/src/ui/main_window.py:476) |
| F3 | medium | Flaw | Kennzahl "Gesamt-Tokenverbrauch" ist semantisch unscharf: `_parse_token_line` setzt den Wert auf den zuletzt geparsten Tokenstand statt garantiert kumulativ zu aggregieren. Bei variierendem CLI-Output kann die Metrik falsch interpretiert werden. | [main_window.py:724](/home/matt/Coding/DADM-UI/src/ui/main_window.py:724), [main_window.py:728](/home/matt/Coding/DADM-UI/src/ui/main_window.py:728), [main_window.py:952](/home/matt/Coding/DADM-UI/src/ui/main_window.py:952) |
| F4 | low | Double Code | Runner-Startlogik ist in `_start_phase` und `_start_rework` weitgehend dupliziert. Erhoeht Divergenzrisiko bei kuenftigen Aenderungen (Signals, Run-ID, Analyse-Hooks). | [main_window.py:693](/home/matt/Coding/DADM-UI/src/ui/main_window.py:693), [main_window.py:558](/home/matt/Coding/DADM-UI/src/ui/main_window.py:558) |
| F5 | low | Design Smell | UI-Schicht greift mehrfach auf private StateMachine-Interna (`_has_more_milestones`) zu; koppelt stark an interne Struktur statt an stabile API. | [main_window.py:262](/home/matt/Coding/DADM-UI/src/ui/main_window.py:262), [main_window.py:622](/home/matt/Coding/DADM-UI/src/ui/main_window.py:622), [main_window.py:652](/home/matt/Coding/DADM-UI/src/ui/main_window.py:652) |

## Dead Code / Double Code Inventory

| Kategorie | Element | Einschaetzung |
|---|---|---|
| dead code | `MainWindow._pre_doku_screen` | entfernen oder wieder aktiv verwenden |
| double code | Runner-Setup `_start_phase` vs `_start_rework` | in gemeinsame Helper-Methode konsolidierbar |
| minor duplication | lokales `import re` in `_split_setup_output` trotz globalem Import | kosmetisch, optional aufraeumen |

## Risk Summary

| # | Risiko | Severity | Blocking |
|---|---|---|---|
| R1 | Falscher Setup-Erfolgszustand (F1) kann Folgephasen mit ungueltiger Ausgangslage starten. | high | yes |
| R2 | Tokenmetriken koennen Analyse-Entscheidungen verfremden (F3). | medium | no |
| R3 | Doppelcode und private Kopplung verlangsamen sichere Weiterentwicklung (F4/F5). | low | no |

## Recommendation for M13 Apply

1. F1 beheben (blocking): Setup-Confirm nur bei `exit_code == 0`, sonst Fehleranzeige und Confirm gesperrt.
2. F2 bereinigen: `_pre_doku_screen` entfernen oder bewusst reaktivieren.
3. F3 definieren: Tokenmetrik als `latest_snapshot` umbenennen oder kumulative Logik implementieren.
4. F4/F5 als Strukturhygiene angehen:
   - Runner-Start helper extrahieren
   - StateMachine-Getter fuer `has_more_milestones` einfuehren und private Feldzugriffe entfernen.

## Next Step

`M13 apply`: priorisierte Loesungsentscheidungen fuer F1..F5 festlegen (ohne Codeaenderung).
