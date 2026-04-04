version: 4
status: draft
date: 2026-03-28
basis: MILESTONE_PLAN_V3.md (M9–M10 abgeschlossen)

---

# Milestone Plan V4 — AI-Auswahl, Modus-Screen, Auto Run & Analyze

## Ziel

Messbarer Endzustand: Der User kann vor dem Projektbrief-Screen einen Modus wählen
(Profil, Coder, Arbeitsmodus). Bei Arbeitsmodus "Auto Run" läuft der DAD-M-Zyklus
vollautomatisch bis zum Ende des Milestone-Plans unter strikter Einhaltung aller
Blocking-Regeln. Bei Arbeitsmodus "Analyze" wird der Auto-Run-Screen um
Laufzeit-, Token- und Human-Decision-Metriken erweitert. Als zweiter Coder steht
neben Claude auch OpenAI Codex über CLI zur Verfügung.

---

## Carried-forward risks (aus M10-Monitor)

| # | Beschreibung | Severity |
|---|---|---|
| R1 | ANSI-Escape-Codes im CLI-Output | low |

---

## M11 — Modus-Screen

**goal:** Neuer Screen zwischen Start und Projektbrief. User wählt Profil,
Coder und Arbeitsmodus. Auswahl wird als Session-Konfiguration gespeichert
und an alle nachfolgenden Screens/Komponenten weitergegeben.

**scope:**
- `src/ui/screens/modus_screen.py` — neu
- `src/ui/main_window.py` — Screen in Stack, Routing Start → Modus → Projektbrief,
  Session-Konfiguration halten
- `src/ui/widgets/sidebar.py` — "Modus" als Nav-Item nach "Start"
- `src/bridge/prompt_builder.py` — Profil-Auswahl aus Session-Konfiguration lesen
  statt hartkodiertem `_PROFILE = "standard"`

**constraints:**
- Profil-Optionen: `Standard`, `Fast`, `Strict`, `Entwickler`
  (Entwickler = development-Profil aus file-registry)
- Coder-Optionen: `Claude`, `Codex`
- Arbeitsmodus-Optionen: `Review`, `Auto Run`, `Analyze`
- Arbeitsmodus `Review` = bisheriges Verhalten (manuell, ein Phase-Screen nach dem anderen)
- Auswahl wird nicht persistiert (Session-only); bei Workflow-Abort zurückgesetzt
- Modus-Screen zeigt sinnvolle Defaults: Profil=Standard, Coder=Claude, Arbeitsmodus=Review

**deliverables:**
- `src/ui/screens/modus_screen.py` mit Radio-Button-Gruppen für alle drei Kategorien
  und "Weiter →"-Button
- `ModusScreen.modus_confirmed = Signal(dict)` — emitiert `{profile, coder, work_mode}`
- `MainWindow._session_config: dict` — hält aktuelle Auswahl
- `prompt_builder.build_prompt()` liest Profil aus übergebenem `profile`-Parameter
  statt globaler Konstante
- Sidebar: "Modus" zwischen "Start" und "Projektbrief"

**acceptance criteria:**
- AC-M11-01: Modus-Screen erscheint nach Klick auf "Starte Projekt" im Start-Screen.
- AC-M11-02: Alle drei Gruppen (Profil/Coder/Arbeitsmodus) sind auswählbar; "Weiter"-Button
  erst aktiv wenn alle drei gewählt (Defaults zählen).
- AC-M11-03: Bestätigung wechselt auf Projektbrief-Screen.
- AC-M11-04: `prompt_builder` verwendet das gewählte Profil (korrekter Card-Set).
- AC-M11-05: Bei Workflow-Abort wird `_session_config` zurückgesetzt.

**risks and assumptions:**
- Codex-Integration (M12) benötigt `_session_config.coder`; Modus-Screen muss
  den Wert korrekt durchreichen | low
- `Entwickler`-Profil = `development` in file-registry — Mapping nötig | low

**dependencies:** M10 (abgeschlossen)
**priority:** P1

---

## M12 — Codex CLI-Integration

**goal:** Neben Claude kann der User OpenAI Codex als Coder wählen. Codex wird
nach dem gleichen Prinzip wie Claude über CLI angesteuert: Subprocess, Output
streaming, Exit-Code-Auswertung.

**scope:**
- `src/bridge/cli_runner.py` — prüfen ob erweiterbar oder zweite Runner-Klasse nötig
- `src/bridge/codex_runner.py` — neu (falls separater Runner sinnvoller)
- `src/bridge/prompt_builder.py` — Codex benötigt ggf. angepasstes Prompt-Format
- `src/ui/main_window.py` — Runner-Auswahl anhand `_session_config["coder"]`

**constraints:**
- Codex CLI-Befehl: `codex` (muss im PATH sein); analog zu `claude`
- Output-Streaming: zeilenweise, identisches Interface wie CliRunner
  (`output_line` Signal, `finished` Signal, `stop()` Methode)
- Kein Cloud-API-Aufruf direkt aus der UI — ausschließlich über lokale CLI
- Falls `codex` nicht im PATH: Fehlermeldung im Phase-Screen, kein Crash
- Prompt-Format für Codex: gleiche Struktur wie Claude-Prompt; ggf. System-Prompt
  als separates Argument wenn Codex CLI das unterstützt

**deliverables:**
- Runner-Abstraktion: `AbstractRunner` oder Duck-Typing-kompatibles Interface
  mit `output_line`, `finished`, `stop()`, `is_running`
- `CliRunner` refaktoriert auf diese Basis (oder bleibt, falls bereits kompatibel)
- `CodexRunner` mit identischem Signal-Interface
- `MainWindow._make_runner(coder: str) -> Runner` — Factory-Methode
- Fehlermeldung im Phase-Screen wenn Codex nicht verfügbar

**acceptance criteria:**
- AC-M12-01: Bei Coder=Claude läuft der Workflow identisch zu bisherigem Verhalten.
- AC-M12-02: Bei Coder=Codex wird `codex` CLI als Subprocess gestartet.
- AC-M12-03: Output-Streaming funktioniert für Codex identisch zu Claude.
- AC-M12-04: `stop()` beendet den Codex-Prozess.
- AC-M12-05: Ist `codex` nicht im PATH, erscheint Fehlermeldung im Phase-Screen.

**risks and assumptions:**
- Codex CLI-Interface (Argumente, Prompt-Übergabe) muss vor Apply verifiziert werden
  — Discover klärt das konkrete CLI-Format | medium
- Codex Exit-Codes ggf. abweichend von Claude | low

**dependencies:** M11
**priority:** P1

---

## M13 — Auto Run Screen

**goal:** Bei Arbeitsmodus "Auto Run" wird nach dem Setup-Screen ein dedizierter
Auto-Run-Screen angezeigt. Der DAD-M-Zyklus läuft vollautomatisch von DISCOVER
bis zum Ende des Milestone-Plans. Blocking-Regeln (Human Decision Trigger,
Rework-Limit) unterbrechen den Lauf wie gehabt.

**scope:**
- `src/ui/screens/auto_run_screen.py` — neu
- `src/ui/main_window.py` — Auto-Run-Logik, Screen-Routing bei work_mode=auto_run,
  automatische Phase-Transitionen ohne User-Bestätigung
- `src/state_machine.py` — prüfen ob Auto-Run ohne neue States abbildbar

**constraints:**
- Auto Run ersetzt `Output bestätigen →`-Button-Klick durch automatischen
  Übergang nach erfolgreicher Phase (Exit-Code 0, kein pending Human Decision)
- Human Decision Trigger unterbricht Auto Run und wechselt auf Human-Decision-Screen;
  nach Entscheidung läuft Auto Run weiter
- `■ Stopp`-Button auf Auto-Run-Screen bleibt — User kann jederzeit pausieren
- Bei Arbeitsmodus "Review" bleibt alles beim bisherigen Verhalten

**deliverables:**
- `AutoRunScreen` mit:
  - Aktueller Milestone-Punkt (z.B. "M2 von 4")
  - Letzter Phase-Output (read-only, scrollbar)
  - Aktuelle Phase (DISCOVER / APPLY / DEPLOY / MONITOR)
  - `■ Stopp`-Button
- `MainWindow._auto_advance()` — wird nach `_on_runner_finished` aufgerufen
  wenn `work_mode == "auto_run"` und Exit-Code 0
- Keine neue State-Machine-States nötig — Auto Run nutzt bestehende Transitions

**acceptance criteria:**
- AC-M13-01: Bei work_mode=auto_run wechselt UI nach Plan-Bestätigung auf Auto-Run-Screen.
- AC-M13-02: Phasen wechseln automatisch ohne Button-Klick (DISCOVER→APPLY→DEPLOY→MONITOR→nächster Milestone).
- AC-M13-03: Auto-Run-Screen zeigt aktuellen Milestone, letzte Phase, letzten Output.
- AC-M13-04: Human Decision Trigger unterbricht Auto Run korrekt; nach Entscheidung läuft er weiter.
- AC-M13-05: `■ Stopp` pausiert den laufenden CLI-Prozess.
- AC-M13-06: Bei work_mode=review bleibt das bisherige Verhalten unverändert.

**risks and assumptions:**
- `_auto_advance()` darf nicht aufgerufen werden wenn Human Decision pending | medium
- Rework-Logik: nach Rework wieder auto-advance wenn Exit-Code 0 | low
- Phase MONITOR → nächster Milestone: bestehende `_on_next_milestone`-Logik
  kann wiederverwendet werden | low

**dependencies:** M12
**priority:** P1

---

## M14 — Analyze-Modus (erweiterter Auto Run)

**goal:** Bei Arbeitsmodus "Analyze" wird der Auto-Run-Screen um vier
Metriken erweitert: Gesamte Runtime-Dauer, aktuelle Phase-Runtime-Dauer,
Token-Verbrauch der AI seit Start, Human-Decision-Zähler.

**scope:**
- `src/ui/screens/auto_run_screen.py` — Analyze-Panel ergänzen
- `src/bridge/cli_runner.py` / `src/bridge/codex_runner.py` — Token-Parsing
  aus CLI-Output (falls verfügbar)
- `src/ui/main_window.py` — Metriken-Tracking, Weitergabe an Screen

**constraints:**
- Runtime-Messung: `QElapsedTimer` oder `datetime` — Gesamtstart bei Plan-Bestätigung,
  Phase-Start bei Screen-Wechsel
- Token-Verbrauch: aus CLI-Output parsen falls Claude/Codex das ausgibt;
  falls nicht verfügbar: "n/a" anzeigen, kein Crash
- Human-Decision-Zähler: inkrementiert bei jedem AWAITING_HUMAN-Eintritt
- Analyze-Panel ist nur sichtbar wenn work_mode == "analyze";
  Auto-Run-Screen bei work_mode == "auto_run" zeigt es nicht

**deliverables:**
- `AutoRunScreen` erhält `show_analyze_panel(visible: bool)` Methode
- Analyze-Panel mit vier Labels: Gesamtlaufzeit, Phase-Laufzeit, Tokens, HD-Zähler
- `MainWindow._metrics: dict` — hält alle vier Werte, wird bei Reset geleert
- `MainWindow._update_metrics()` — aktualisiert Screen bei jedem Phase-Wechsel
  und nach Runner-Finished

**acceptance criteria:**
- AC-M14-01: Bei work_mode=analyze ist das Analyze-Panel sichtbar.
- AC-M14-02: Gesamtlaufzeit zählt ab Plan-Bestätigung hoch (sekundengenau).
- AC-M14-03: Phase-Laufzeit resettet bei jedem Phase-Wechsel.
- AC-M14-04: Human-Decision-Zähler inkrementiert korrekt bei AWAITING_HUMAN.
- AC-M14-05: Token-Feld zeigt "n/a" wenn CLI keinen Token-Output liefert.
- AC-M14-06: Bei work_mode=auto_run ist das Analyze-Panel nicht sichtbar.

**risks and assumptions:**
- Token-Parsing ist CLI-abhängig und kann sich bei Updates ändern | low
- QTimer für Live-Laufzeit-Update nötig (1s Intervall) | low

**dependencies:** M13
**priority:** P2

---

## Hinweise / Lücken

- **`_PROFILE` Konstante** in `prompt_builder.py` ist aktuell hartkodiert auf `"standard"` —
  wird in M11 durch Session-Parameter ersetzt.
- **Codex CLI-Format** muss in M12-Discover verifiziert werden bevor Apply.
- **Auto-Run + Human Decision**: Der Human-Decision-Screen hat bereits einen
  `abort_requested`-Button; ein "Weiter (Auto Run fortsetzen)"-Button ist nach
  `decision_submitted` nicht nötig — `_on_state_changed` übernimmt das Routing.
- **Analyze-Panel Timer**: `QTimer` mit 1000ms Intervall für Live-Anzeige der
  Laufzeit-Labels — muss bei Stopp pausiert und bei Weiter fortgesetzt werden.
- **R1 carry-forward** (ANSI-Codes): kann in M13-Discover als Scope aufgenommen
  werden, da Auto-Run-Screen neuer Output-View entsteht.
