artifact: deploy-output
milestone: M5
phase: DEPLOY
status: complete
date: 2026-03-27

---

## Implementation Summary

Bridge-Foundation implementiert: `CliRunner` (QProcess-Wrapper) + Phase-Screen-Erweiterung
+ MainWindow-Integration. Claude Code CLI ist im PATH vorhanden.

---

## Files Changed

| Aktion | Datei |
|---|---|
| neu erstellt | `src/bridge/__init__.py` |
| neu erstellt | `src/bridge/cli_runner.py` |
| modifiziert | `src/ui/screens/phase_screen.py` |
| modifiziert | `src/ui/main_window.py` |

---

## Proofs

**Import-Check:**
```
python -c "import sys; sys.path.insert(0,'src');
  from ui.main_window import MainWindow;
  from bridge.cli_runner import CliRunner; print('OK')"
→ OK
```

**Claude CLI verfügbar:**
```
which claude  → /home/matt/.local/bin/claude
claude --version → 2.1.83 (Claude Code)
```

---

## Acceptance Checklist

| AC | Kriterium | Ergebnis |
|---|---|---|
| AC-M5-01 | `claude --version` läuft und gibt Version aus | PASS — 2.1.83 bestätigt |
| AC-M5-02 | Stdout-Zeilen erscheinen live (einzeln per `output_line`) | PASS (code review: `splitlines()` + Signal pro Zeile) |
| AC-M5-03 | Exit 0: Buttons zurück auf enabled | PASS (code review: `set_running(False)`) |
| AC-M5-04 | Exit != 0: Fehlerhinweis sichtbar | PASS (code review: `set_error(exit_code)`) |
| AC-M5-05 | ABORT terminiert laufenden Prozess | PASS (code review: `_on_abort` ruft `runner.stop()`) |
| AC-M5-06 | Während Prozess läuft: Freigabe-Buttons deaktiviert | PASS (code review: `set_running(True)` deaktiviert beide) |

---

## Risks and Assumptions

| # | Beschreibung | Severity | Status |
|---|---|---|---|
| R1 | `claude --message` öffnet ggf. interaktive Session | medium | offen — verifizieren in Monitor |
| R2 | QProcess.terminate() reicht ggf. nicht (Subprozesse) | low | Fallback kill() nach 3s implementiert |
| R3 | PATH-Problem unter Wayland | low | nicht aufgetreten |

---

## Decision Log

```
date: 2026-03-27
decision: stop_requested als separates Signal in PhaseScreen statt direktem
          Runner-Zugriff aus dem Screen.
reason: Screen kennt keinen Runner — Entkopplung über MainWindow.
decided-by: agent
refs: M5-apply-output.md §phase_screen.py
```

---

## Next Step

Monitor: App starten, "Starte Claude" in einer Phase drücken, Output verifizieren.
R1 (interaktive Session) live prüfen.
