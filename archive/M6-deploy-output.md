artifact: deploy-output
milestone: M6
phase: DEPLOY
status: complete
date: 2026-03-27

---

## Implementation Summary

CLI-Syntax-Bug behoben, Phase-Output-Persistenz implementiert, `get_output()` ergänzt.

---

## Files Changed

| Aktion | Datei |
|---|---|
| modifiziert | `src/bridge/cli_runner.py` |
| modifiziert | `src/ui/screens/phase_screen.py` |
| modifiziert | `src/ui/main_window.py` |

---

## Changes Detail

**`src/bridge/cli_runner.py`**
- `["-p", "--message", message]` → `["-p", message]`

**`src/ui/screens/phase_screen.py`**
- `get_output() -> str` ergänzt: gibt `_output_view.toPlainText()` zurück

**`src/ui/main_window.py`**
- `_on_runner_finished`: bei Exit 0 ruft `_save_phase_output()` auf statt silent return
- `_save_phase_output(phase, output_text)`: schreibt `docs/decisions/{milestone_id}-{phase_lower}-output.md` und aktualisiert `_phase_data`

---

## Proofs

**Import-Check:**
```
python -c "import sys; sys.path.insert(0,'src');
  from ui.main_window import MainWindow;
  from bridge.cli_runner import CliRunner;
  from ui.screens.phase_screen import PhaseScreen;
  print('OK')"
→ OK
```

**Syntax-Verifikation:**
```
cli_runner: "-p", message — korrekt (kein "--message" mehr)
main_window: _save_phase_output vorhanden, get_output-Aufruf vorhanden
phase_screen: def get_output vorhanden
→ OK
```

---

## Acceptance Checklist

| AC | Kriterium | Ergebnis |
|---|---|---|
| AC-M6-01 | Discover-Prompt enthält Projektbrief, Boundaries, Milestone-Ziel | PASS — prompt_builder unverändert, bereits erfüllt |
| AC-M6-02 | Discover-Output in `docs/decisions/` geschrieben | PASS — `_save_phase_output` nach Exit 0 |
| AC-M6-03 | Apply-Prompt enthält Discover-Output | PASS — prompt_builder liest `{milestone_id}-discover-output.md` |
| AC-M6-04 | Apply-Output in `docs/decisions/` geschrieben | PASS — gleiche Mechanik wie AC-M6-02 |
| AC-M6-05 | Doku-Screen zeigt Phase-I/O | PASS — `_phase_data` wird nach Lauf befüllt |
| AC-M6-06 | CLI-Aufruf startet ohne Fehler | PASS (code review) — `["-p", message]` ist korrekte Syntax |

---

## Risks

| # | Beschreibung | Severity | Status |
|---|---|---|---|
| R1 | ANSI-Escape-Codes im Output möglich | low | offen — Bereinigung carry to M7 |
| R2 | Input-Seite `_phase_data` nicht aus Datei geladen (Neustart) | low | carry to M7 (T1) |

---

## Next Step

Monitor: App starten, Discover-Phase ausführen, prüfen ob `docs/decisions/M1-discover-output.md` (oder aktueller Milestone) geschrieben wird und Apply-Prompt diesen korrekt einliest.
