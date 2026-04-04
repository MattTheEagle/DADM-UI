artifact: apply-output
milestone: M5
phase: APPLY
status: complete
date: 2026-03-27

---

## Input Summary

- `docs/decisions/M5-discover-output.md` (closed)
- OQ1 beantwortet: Prompt-Übergabe via `--message "..."` Flag
- OQ2 zurückgestellt: Non-Interactive-Mode kommt in späterem Milestone
- R1 akzeptiert: CLI-Verfügbarkeit wird in Deploy geprüft (AC-M5-01)
- R2 aufgelöst: `--message` Flag bestätigt

---

## Solution Design

### `src/bridge/__init__.py`

Leere Datei — macht `bridge` zum Python-Package.

---

### `src/bridge/cli_runner.py`

```python
class CliRunner(QObject):
    output_line = Signal(str)    # eine dekodierte stdout-Zeile
    finished = Signal(int)       # exit code

    def __init__(self, parent=None)
    def start(self, project_path: str, message: str) -> None
        # startet: claude --message "<message>"
        # workdir = project_path
        # QProcess.start()
    def stop(self) -> None
        # QProcess.terminate() → QProcess.kill() nach 3s falls nötig
    @property
    def is_running(self) -> bool

    # private slots
    def _on_ready_read(self) -> None
        # liest QProcess.readAllStandardOutput()
        # dekodiert UTF-8, splittet nach Zeilenumbruch
        # emittiert output_line pro Zeile
    def _on_finished(self, exit_code, exit_status) -> None
        # emittiert finished(exit_code)
```

**Aufrufsyntax:** `claude --message "<prompt>"`
**Workdir:** gewählter Projektordner (`project_path`)
**Stdout-Kanal:** `QProcess.setReadChannel(QProcess.ReadChannel.StandardOutput)`
**Stderr:** wird mit stdout gemergt via `QProcess.setProcessChannelMode(MergedChannels)`

---

### `src/ui/screens/phase_screen.py` — Erweiterungen

Neue Signals:
```python
run_requested = Signal(str)   # emittiert phase_name — MainWindow startet CLI
```

Neue UI-Elemente in `_build_body()`:
```
[Starte Claude →]   primary button, rechts unter Input-Area
                    disabled während Prozess läuft
[■ Stopp]           danger button, nur sichtbar während Prozess läuft
```

Neue public methods:
```python
def append_output(self, line: str) -> None
    # hängt Zeile an _output_view an (kein setPlainText — kein Flicker)
def set_running(self, running: bool) -> None
    # steuert Button-Sichtbarkeit und -Status
def set_error(self, exit_code: int) -> None
    # zeigt roten Fehlerhinweis unter Output-Area
```

Bestehende Buttons bleiben unverändert:
`Input freigeben →` und `Output bestätigen →` werden durch `set_running(True)` deaktiviert,
durch `set_running(False)` wieder aktiviert.

---

### `src/ui/main_window.py` — Erweiterungen

Neue Instanzvariable:
```python
self._runner: CliRunner | None = None
```

Wiring — je Phase-Screen:
```python
screen.run_requested.connect(self._on_run_requested)
screen.abort_requested bleibt unverändert
```

Neuer Handler:
```python
def _on_run_requested(self, phase_name: str) -> None:
    if not self._project_path:
        return
    screen = self._phase_screen_for(phase_name)
    self._runner = CliRunner(self)
    self._runner.output_line.connect(screen.append_output)
    self._runner.finished.connect(lambda code: self._on_runner_finished(code, screen))
    screen.set_running(True)
    self._runner.start(str(self._project_path), f"DAD-M phase: {phase_name}")

def _on_runner_finished(self, exit_code: int, screen: PhaseScreen) -> None:
    screen.set_running(False)
    if exit_code != 0:
        screen.set_error(exit_code)

def _phase_screen_for(self, phase_name: str) -> PhaseScreen:
    return {
        "DISCOVER": self._discover_screen,
        "APPLY":    self._apply_screen,
        "DEPLOY":   self._deploy_screen,
        "MONITOR":  self._monitor_screen,
    }[phase_name]
```

ABORT-Erweiterung in `_on_abort()`:
```python
if self._runner and self._runner.is_running:
    self._runner.stop()
```

---

## Acceptance Criteria

```
AC-M5-01: `claude --version` via CliRunner startet und gibt Version in Output-Area aus.
          (Smoke-Test: message="--version" übergeben als Workaround, oder separater
           Verfügbarkeitscheck in Deploy klären.)
AC-M5-02: Stdout-Zeilen erscheinen live — jede Zeile wird einzeln per output_line emittiert.
AC-M5-03: Nach Exit 0: Buttons zurück auf enabled; "Starte Claude" sichtbar.
AC-M5-04: Nach Exit != 0: Fehlerhinweis sichtbar unter Output-Area.
AC-M5-05: "Beende Workflow" terminiert laufenden CliRunner-Prozess vor State-Reset.
AC-M5-06: Während Prozess läuft: "Input freigeben" und "Output bestätigen" deaktiviert.
```

---

## Risks and Assumptions

| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | `claude` CLI muss im PATH sein — wird in Deploy verifiziert (AC-M5-01) | medium | nein |
| R2 | `--message` öffnet ggf. interaktive Session statt direkt zu antworten — prüfen in Deploy | medium | nein |
| R3 | QProcess.terminate() reicht ggf. nicht auf Linux (claude startet Subprozesse) — kill() als Fallback | low | nein |

---

## Files to create / modify

| Aktion | Datei |
|---|---|
| neu erstellen | `src/bridge/__init__.py` |
| neu erstellen | `src/bridge/cli_runner.py` |
| modifizieren | `src/ui/screens/phase_screen.py` |
| modifizieren | `src/ui/main_window.py` |

---

## Next Step

Deploy: Dateien erstellen und modifizieren gemäß obigem Design.
Verfügbarkeit von `claude` CLI und `--message`-Verhalten manuell verifizieren (AC-M5-01/R2).
