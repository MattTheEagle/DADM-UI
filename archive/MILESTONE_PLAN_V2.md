version: 2
status: draft
date: 2026-03-27
basis: MILESTONE_PLAN_V1.md (M1–M4 completed) + Discover output 2026-03-27

---

# Milestone Plan V2 — DADM-UI VS Code / Claude Code Bridge

## Ziel

Die DADM-UI wird von einem reinen Showcase-UI zu einem funktionsfähigen DAD-M
Steuermodul ausgebaut. Eine Bridge zu VS Code über die Claude Code CLI ermöglicht
es, die vier Workflow-Phasen (Discover, Apply, Deploy, Monitor) tatsächlich durch
Claude Code auszuführen. Die UI übernimmt die Steuerung, Freigabe und Dokumentation.

---

## Carried-forward risks (aus M4-Monitor)

| # | Beschreibung | Severity |
|---|---|---|
| R1 | `_phase_data` nur in-memory — kein Datei-I/O | info |
| R2 | `_current_milestone_id` hardcoded auf "M1" | low |
| R3 | `decision`-Feld in HumanDecisionDialog immer "approve" | low |

---

## M5 — Bridge Foundation: Claude Code CLI Integration

**goal:** Die UI kann einen Claude Code CLI-Prozess starten, seinen stdout/stderr
live anzeigen und dessen Exit-Code auswerten.

**scope:**
- `src/bridge/` (neues Verzeichnis)
- `src/bridge/__init__.py`
- `src/bridge/cli_runner.py` — QProcess-Wrapper für `claude` CLI
- `src/ui/screens/phase_screen.py` — Output-Area von read-only auf live-feed umstellen
- `src/ui/main_window.py` — Bridge-Instanz einbinden

**constraints:**
- Kein eigener AI-Call — nur `claude` CLI wird als Prozess gestartet.
- Die CLI wird ausschließlich innerhalb des gewählten Projektordners ausgeführt.
- Keine neuen Dependencies außer was PySide6 bereits mitbringt (QProcess).

**deliverables:**
- `cli_runner.py`: QProcess-basiert, emittiert `output_line(str)`, `finished(int)` Signals.
- Phase-Screen zeigt live-gestreamten Output in der Output-Area.
- Start/Stop-Kontrolle: "Starte Claude" Button in der Phase-Screen, während Prozess
  läuft deaktiviert; nach Abschluss wieder aktiv.
- Fehlerfall: Exit-Code != 0 wird in der UI als Fehlerstatus angezeigt.

**acceptance criteria:**
- AC-M5-01: `claude --version` Aufruf startet und zeigt Version in Output-Area.
- AC-M5-02: Stdout-Zeilen erscheinen live (kein Warten auf Prozessende).
- AC-M5-03: Prozessende (Exit 0) setzt Button-Status korrekt zurück.
- AC-M5-04: Prozessende (Exit != 0) zeigt Fehlerhinweis in der UI.
- AC-M5-05: "Beende Workflow" terminiert einen laufenden Prozess sauber.

**risks and assumptions:**
- `claude` CLI ist im PATH des Nutzers vorhanden — medium (prüfen in Deploy)
- QProcess funktioniert unter Linux/Wayland — low
- Stdout-Encoding ist UTF-8 — assumed low

**dependencies:** M4 (completed)

**priority:** P1

---

## M6 — Phase Prompts: Discover & Apply

**goal:** Die UI generiert für Discover und Apply automatisch den richtigen
DAD-M-Prompt und übergibt ihn an die Claude Code CLI.

**scope:**
- `src/bridge/prompt_builder.py` — baut phase-spezifische Prompts aus context/-Dateien
- `src/bridge/cli_runner.py` — erweitern um Prompt-Übergabe (stdin oder flag)
- `context/setup/` — Dateien werden als Prompt-Input gelesen
- `docs/decisions/` — Phase-Outputs werden als Artefakt geschrieben

**constraints:**
- Prompt-Templates basieren auf `.dadm-main-framework/framework/prompts/` (read-only).
- Kein direktes Schreiben in `.dadm-main-framework/`.
- Phase-Output wird in `docs/decisions/{milestone-id}-{phase}-output.md` geschrieben.

**deliverables:**
- `prompt_builder.py`: erzeugt Discover-Prompt und Apply-Prompt aus projectbrief,
  boundaries, milestone-plan und vorherigen Phase-Outputs.
- Discover-Phase: UI startet Claude mit korrektem Prompt, Output erscheint live,
  wird in Datei gespeichert.
- Apply-Phase: analog, Discover-Output als Input.
- `_phase_data` in main_window wird aus Datei geladen (behebt M4-R1).

**acceptance criteria:**
- AC-M6-01: Discover-Prompt enthält Projektbrief, Boundaries und Milestone-Ziel.
- AC-M6-02: Discover-Output wird in `docs/decisions/` geschrieben.
- AC-M6-03: Apply-Prompt enthält Discover-Output als Input.
- AC-M6-04: Apply-Output wird in `docs/decisions/` geschrieben.
- AC-M6-05: Doku-Screen zeigt Discover- und Apply-Input/Output aus Datei.

**risks and assumptions:**
- Claude Code CLI akzeptiert Prompt via stdin oder Flag — medium (verifizieren in Discover)
- Prompt-Länge bleibt im Context-Window — low (Milestone-Größe: 4-5 Ziele)
- `.dadm-main-framework` Prompt-Templates sind kompatibel — assumed low

**dependencies:** M5

**priority:** P1

---

## M7 — Phase Prompts: Deploy & Monitor + Milestone-ID Tracking

**goal:** Deploy und Monitor werden analog zu M6 vollständig verdrahtet. Außerdem
wird `_current_milestone_id` dynamisch verwaltet (behebt M4-R2).

**scope:**
- `src/bridge/prompt_builder.py` — Deploy- und Monitor-Prompts ergänzen
- `src/ui/main_window.py` — Milestone-ID-Inkrement nach MONITOR-Abschluss
- `docs/decisions/` — Deploy- und Monitor-Outputs

**constraints:**
- Milestone-ID folgt dem Schema `M{n}` und wird aus der Anzahl abgeschlossener
  Zyklen abgeleitet, nicht aus dem Plan-Text.
- Deploy-Prompt enthält Apply-Output als Input.
- Monitor-Prompt enthält Deploy-Output als Input.

**deliverables:**
- Vollständiger Zyklus Discover → Apply → Deploy → Monitor via Claude Code CLI.
- Milestone-ID wird nach jedem Monitor-Abschluss inkrementiert.
- Alle vier Phase-Outputs landen in `docs/decisions/`.
- Doku-Screen zeigt alle vier Phasen aus Dateien.

**acceptance criteria:**
- AC-M7-01: Vollständiger Zyklus (4 Phasen) läuft ohne manuellen Eingriff durch.
- AC-M7-02: Milestone-ID nach erstem Zyklus = "M1", nach zweitem = "M2".
- AC-M7-03: Alle vier Phase-Output-Dateien existieren nach einem Zyklus.
- AC-M7-04: Monitor-Output enthält Validierungsergebnis des Deploy-Outputs.

**risks and assumptions:**
- Claude Code Deploy-Output ist deterministisch genug für Monitor-Input — medium
- Laufzeit eines vollen Zyklus ist akzeptabel für manuelle Freigaben — low

**dependencies:** M6

**priority:** P1

---

## M8 — Human Decision: vollständige Option-Auswahl + Integration

**goal:** HumanDecisionDialog wird zu einem echten Entscheidungsgateway:
approve/reject/modify/defer sind wählbar. Behebt M4-R3. Integration mit
Prompt-Builder: nach `modify` oder `reject` wird ein Rework-Prompt erzeugt.

**scope:**
- `src/ui/widgets/human_decision_dialog.py` — Option-Auswahl ergänzen
- `src/bridge/prompt_builder.py` — Rework-Prompt nach reject/modify
- `docs/decisions/` — Human-Decision-Artefakt mit korrektem `decision`-Feld
- `.dadm-main-framework/framework/templates/rework-plan.md` (read-only Referenz)

**constraints:**
- Dialog-Logik: bei `approve` → weiter; bei `reject`/`modify` → Rework-Prompt
  erzeugen und Phase wiederholen; bei `defer` → Phase pausieren (AWAITING_HUMAN bleibt).
- Keine neuen Abhängigkeiten.

**deliverables:**
- Dialog zeigt Radio-Buttons: approve / reject / modify / defer.
- `decision`-Feld in der geschriebenen Datei entspricht der gewählten Option.
- Bei reject/modify: Rework-Prompt wird erzeugt und an CLI übergeben.
- Bei defer: UI bleibt in AWAITING_HUMAN bis erneute Eingabe.

**acceptance criteria:**
- AC-M8-01: Alle vier Optionen sind wählbar und werden korrekt in die Datei geschrieben.
- AC-M8-02: `approve` führt zum nächsten Zustand.
- AC-M8-03: `reject`/`modify` startet Rework-Prompt in der aktuellen Phase.
- AC-M8-04: `defer` hält AWAITING_HUMAN aufrecht bis erneute Submission.

**risks and assumptions:**
- Rework-Limit aus `governance/rework-and-escalation.md` muss implementiert werden — medium
- Rework-Prompt-Format aus Template ableitbar — low

**dependencies:** M7

**priority:** P2
