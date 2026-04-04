version: 6
status: approved
date: 2026-03-31
basis: MILESTONE_PLAN_V5.md + Code-Analyse vom 2026-03-31
decisions:
  OQ-V6-01: "Option B — gedämpfter Akzentton (#a0a0e0)"
  OQ-V6-02: "Option B — extrahierte projectbrief.md + boundaries.md"
  M24: freigegeben
  M25: in M19 integriert
  M26: freigegeben

---

# Milestone Plan V6 — UI-Konsolidierung & KI-geführtes Setup

## Kontext & Befund (Code-Analyse)

| Befund | Detail |
|---|---|
| `AutoRunScreen` ist bereits der vollständige Working-Screen | Output, Input, Submit, Analyze-Panel, mode-basierte Controls — alles implementiert |
| `PhaseScreen` ist dead code | Instanziiert in `MainWindow`, aber `_STATE_TO_SCREEN` routet alle Phasenzustände auf `"auto-run"`. Nur noch als Output-Buffer für `_start_rework()` genutzt |
| `HumanDecisionScreen` ist ein Screen-Wechsel | Bei `AWAITING_HUMAN` wechselt die UI auf diesen Screen, obwohl `AutoRunScreen` die Submit-Logik dafür bereits hat |
| `ProjektbriefScreen` + `BoundariesScreen` + `FormScreen` | Werden durch KI-geführten `SetupScreen` ersetzt |
| `styles.py` nutzt Catppuccin-Blautöne | `#89b4fa` als Primärfarbe — wird durch gedämpften Akzentton `#a0a0e0` ersetzt |
| ANSI-Escape-Codes im Output | Carried-forward risk R1 aus V4/V5 |

## Carried-forward risks

| # | Beschreibung | Severity |
|---|---|---|
| R1 | ANSI-Escape-Codes im CLI-Output erscheinen roh im Output-Feld | low |

## Entscheidungen

| ID | Entscheidung |
|---|---|
| OQ-V6-01 | **Option B** — KI extrahiert separates `projectbrief.md` + `boundaries.md` aus dem Konversations-Output |
| OQ-V6-02 | **Option B** — Gedämpfter Akzentton `#a0a0e0` (Blau-Grau) als Primärfarbe statt reinem Grau |

---

## M19 — Tote PhaseScreens entfernen

**goal:** Die vier ungenutzten `PhaseScreen`-Instanzen und die Klasse `PhaseScreen` selbst
aus dem Projekt entfernen. Das Routing läuft bereits vollständig über `AutoRunScreen`.

**scope:**
- `src/ui/screens/phase_screen.py` — Datei löschen
- `src/ui/main_window.py`:
  - Import, Instanziierung (`_discover_screen`, `_apply_screen`, `_deploy_screen`, `_monitor_screen`) und deren Signal-Verbindungen entfernen
  - `_phase_screen_for()` entfernen
  - `_start_rework()`: Output-Verbindung direkt auf `_auto_run_screen` umstellen
  - `_start_phase()`: doppelten `output_line`-Connect auf `screen.append_output` entfernen (Zeile 546)
  - `_on_runner_finished()`: `screen`-Parameter entfernen, alles auf `_auto_run_screen`
  - `_on_abort()`: `screen.reset()`-Schleife für die toten Screens entfernen

**constraints:**
- `_auto_run_screen` übernimmt alleinig Output-Streaming, `set_running()`, `set_error()`.
- `get_output()` für `_save_phase_output()` kommt danach aus `_auto_run_screen.get_output()`.
- Kein Verlust von Funktionalität.

**deliverables:**
- `phase_screen.py` gelöscht.
- `MainWindow` ohne tote Instanzen, Importe und Verbindungen.

**acceptance criteria:**
- AC-M19-01: `phase_screen.py` existiert nicht mehr.
- AC-M19-02: Alle 4 Phasen laufen über `AutoRunScreen`.
- AC-M19-03: Rework-Pfad funktioniert korrekt über `_auto_run_screen`.
- AC-M19-04: Kein Import-Fehler beim Start.

**dependencies:** keine
**priority:** P1

---

## M20 — HumanDecisionScreen in AutoRunScreen integrieren

**goal:** `HumanDecisionScreen` als eigenständigen Screen entfernen. `AWAITING_HUMAN`
bleibt auf `"auto-run"`. Das Human-Decision-Artifact wird im Output-Feld des
`AutoRunScreen` angezeigt; der User antwortet über das Eingabefeld (bereits implementiert
via `_on_working_submit()`).

**scope:**
- `src/ui/screens/human_decision_screen.py` — Datei löschen
- `src/ui/main_window.py`:
  - `_STATE_TO_SCREEN[AWAITING_HUMAN]` von `"human-decision"` auf `"auto-run"` ändern
  - Import und Instanziierung von `HumanDecisionScreen` entfernen
  - Signal-Verbindungen (`decision_submitted`, `deferred`, `abort_requested`) entfernen
  - `_on_state_changed()` AWAITING_HUMAN-Zweig: Artifact-Text via `_auto_run_screen.append_output()` anzeigen

**constraints:**
- `_on_working_submit()` und `_on_human_decision_submitted()` bleiben unverändert.
- Das Artifact erscheint als Textblock im Output-Feld, damit der User den Kontext sieht.

**deliverables:**
- `human_decision_screen.py` gelöscht.
- `AWAITING_HUMAN` routet auf `"auto-run"`.

**acceptance criteria:**
- AC-M20-01: `human_decision_screen.py` existiert nicht mehr.
- AC-M20-02: Bei `AWAITING_HUMAN` kein Screen-Wechsel weg von `"auto-run"`.
- AC-M20-03: Artifact erscheint im Output-Feld.
- AC-M20-04: Entscheidung per Eingabefeld funktioniert wie zuvor.

**dependencies:** M19
**priority:** P1

---

## M21 — KI-geführtes Setup: ModusScreen-Erweiterung + neuer SetupScreen

**goal:** Projektbrief und Boundaries werden nicht mehr über Formular-Screens ausgefüllt,
sondern durch einen KI-geführten Konversations-Screen. Der `ModusScreen` erhält einen
neuen Konfigurationspunkt "Eingaben" mit den Optionen `Normal` und `Fortgeschritten`.
Nach der Modus-Bestätigung geht es direkt auf den neuen `SetupScreen`. Danach folgt
der `MilestonesScreen` wie bisher.

### ModusScreen-Änderung

Neuer Abschnitt "Eingaben" (nach "Arbeitsmodus") mit zwei Radio-Optionen:

| Option | Verhalten im SetupScreen |
|---|---|
| `Normal` | Anzeigefenster zeigt: "Wie lautet deine Idee?", "Welches Problem soll sie lösen?", "Hast du bereits konkrete Vorstellungen zur Umsetzung?" |
| `Fortgeschritten` | Anzeigefenster zeigt die konkreten Felder aus Projektbrief und Boundaries als beschriftete Fragen (Projektname, Ziel, Messbarer Endzustand, Technologien, Zeitrahmen, Nicht-Ziele, Erlaubte Änderungsbereiche, Verbotene Bereiche, Dependency-Änderungen, Netzwerkzugriff, Pflichtbeweise, Milestone-Größe) |

### SetupScreen (neu)

Layout:
- **Header:** "Setup" + "Beende Workflow"-Button
- **Großes Anzeigefenster (read-only):** Zeigt initial die Einstiegsfragen (je nach Eingaben-Modus). KI-Output wird laufend angehängt.
- **Kleines Eingabefenster + "Senden"-Button:** User tippt Eingabe/Antworten.
- **"Plan bestätigen"-Button:** Deaktiviert. Wird freigeschaltet sobald `## M\d+` im Output erkennbar ist.

### Prompt-Logik

**Erster Send:**
```
Lese AI_BIOS und folge den Anweisungen.

profile: <gewähltes Profil>

<User-Eingabe>
```

**Folge-Sends** (ab zweitem Klick auf Senden):
Nur die User-Eingabe wird an den laufenden Prozess geschickt (wie im `AutoRunScreen`).

Die KI stellt Rückfragen bis sie genug Informationen hat, dann erstellt sie
Projektbrief, Boundaries und Milestone-Plan. Sobald `## M\d+` im Output erscheint,
wird "Plan bestätigen" aktiv.

### Datei-Persistenz (OQ-V6-01: Option B)

Beim Klick auf "Plan bestätigen" extrahiert die UI aus dem KI-Output:
- **`context/setup/projectbrief.md`** — Abschnitt zwischen erkannten Projektbrief-Markierungen
- **`context/setup/boundaries.md`** — Abschnitt zwischen erkannten Boundaries-Markierungen
- **`context/setup/milestone-plan.md`** — Abschnitt ab erstem `## M\d+`

Fallback: Falls Extraktion fehlschlägt, wird der gesamte Output als
`context/setup/setup-conversation.md` gespeichert und `prompt_builder.py`
liest diese Datei als Kontext-Quelle.

**scope:**
- `src/ui/screens/modus_screen.py` — Abschnitt "Eingaben" hinzufügen, Signal `modus_confirmed` um `input_mode`-Key erweitern
- `src/ui/screens/setup_screen.py` — neue Datei
- `src/ui/screens/projektbrief_screen.py` — Datei löschen
- `src/ui/screens/boundaries_screen.py` — Datei löschen
- `src/ui/widgets/form_screen.py` — Datei löschen
- `src/ui/main_window.py`:
  - Import/Instanziierung von `ProjektbriefScreen`, `BoundariesScreen` entfernen
  - Neue `SetupScreen`-Instanz einbauen (`"setup"` als Stack-Key)
  - `_on_modus_confirmed()`: direkt auf `"setup"` wechseln, `input_mode` an `SetupScreen` übergeben
  - `_on_projektbrief_saved()`, `_on_boundaries_saved()`, `_on_back_to_projektbrief_from_*()`, `_on_back_to_boundaries_from_*()` entfernen
  - Neue Signal-Verbindungen für `SetupScreen`
  - `_write_projectbrief()`, `_write_boundaries()` bleiben, werden jetzt vom `SetupScreen`-Handler aufgerufen
  - `_archive_projektbrief_set()`, `_archive_boundaries_set()` zu `_archive_setup_set()` zusammenführen
- `src/bridge/prompt_builder.py`:
  - `build_prompt()` für `"PLAN"`: liest zusätzlich `setup-conversation.md` als Fallback
  - Neuer Prompt-Typ `"SETUP"` für den ersten KI-Aufruf im SetupScreen

**constraints:**
- `MilestonesScreen` und Downstream-Workflow unverändert.
- State Machine unverändert — `SETUP`-State deckt den SetupScreen ab.
- `_count_milestones()` und `_on_plan_runner_finished()` unverändert.
- "Plan bestätigen" nur aktiv wenn `## M\d+` im Output erkennbar.

**deliverables:**
- `setup_screen.py` (neu).
- `modus_screen.py` mit "Eingaben"-Abschnitt.
- `projektbrief_screen.py`, `boundaries_screen.py`, `form_screen.py` gelöscht.
- `main_window.py` ohne FormScreen-Logik.
- `prompt_builder.py` mit SETUP-Prompt.

**acceptance criteria:**
- AC-M21-01: Nach Modus-Bestätigung erscheint `SetupScreen`.
- AC-M21-02: `Normal`-Modus zeigt 3 offene Einstiegsfragen.
- AC-M21-03: `Fortgeschritten`-Modus zeigt alle Projektbrief- und Boundaries-Felder.
- AC-M21-04: Erster Send schickt Prompt mit AI_BIOS-Anweisung + Profil + User-Eingabe.
- AC-M21-05: KI-Output erscheint fortlaufend im Anzeigefenster.
- AC-M21-06: "Plan bestätigen" wird aktiv sobald `## M\d+` im Output erkennbar ist.
- AC-M21-07: Nach "Plan bestätigen" wechselt die UI auf `MilestonesScreen`.
- AC-M21-08: `projectbrief.md`, `boundaries.md` und `milestone-plan.md` werden persistiert.
- AC-M21-09: `projektbrief_screen.py`, `boundaries_screen.py`, `form_screen.py` existieren nicht mehr.

**dependencies:** M20
**priority:** P1

---

## M22 — Graustufen-Theme: styles.py bereinigen

**goal:** Catppuccin-Blautöne in `styles.py` durch ein konsistentes Graustufen-System
mit gedämpftem Akzentton `#a0a0e0` (Blau-Grau) als Primärfarbe ersetzen.

**Neue Farbpalette (OQ-V6-02: Option B — gedämpfter Akzentton):**

| Konstante | Aktuell | Neu |
|---|---|---|
| `BTN_PRIMARY` bg | `#89b4fa` (Catppuccin-Blau) | `#a0a0e0` (gedämpftes Blau-Grau) |
| `BTN_PRIMARY` fg | `#1e1e2e` | `#111111` |
| `BTN_PRIMARY` hover | `#b4befe` | `#b8b8f0` |
| `BTN_GENERATE` bg | `#89b4fa` | `#a0a0e0` |
| `BTN_GENERATE` hover | `#b4befe` | `#b8b8f0` |
| `BTN_SECONDARY` border/text | `#89b4fa` | `#a0a0e0` |
| `BTN_SECONDARY` hover bg | `#89b4fa20` | `#a0a0e020` |
| `BTN_NEUTRAL` border | `#45475a` | `#444444` |
| `BTN_NEUTRAL` text | `#cdd6f4` | `#d0d0d0` |
| `BTN_NEUTRAL` hover bg | `#313244` | `#2f2f2f` |
| `BTN_SUCCESS` | `#a6e3a1` (Grün) | behalten |
| `BTN_DANGER` | `#f38ba8` (Rot) | behalten |
| `disabled` bg | `#1e1e2e` | `#1b1b1b` |
| `disabled` border | `#313244` | `#2b2b2b` |
| `disabled` text | `#585b70` | `#666666` |

**scope:**
- `src/ui/styles.py` — alle Farbwerte ersetzen
- `src/ui/main_window.py` — `DARK_STYLE` auf Konsistenz prüfen
- Hardcoded Farbwerte in allen verbleibenden Screens (`auto_run_screen.py`, `modus_screen.py`, `milestones_screen.py`, `doku_screen.py`, `start_screen.py`, `setup_screen.py`)

**constraints:**
- `BTN_DANGER` und `BTN_SUCCESS` behalten ihre Signalfarben unverändert.
- Text-Kontrast mind. 4.5:1 auf allen Flächen.
- Keine hardcoded Catppuccin-Werte mehr in `src/`.

**acceptance criteria:**
- AC-M22-01: Kein `#89b4fa`, `#b4befe`, `#1e1e2e`, `#313244`, `#cdd6f4` mehr in `src/`.
- AC-M22-02: Alle Button-Typen visuell unterscheidbar.
- AC-M22-03: Text auf allen Screens lesbar.
- AC-M22-04: `BTN_DANGER` und `BTN_SUCCESS` behalten ihre Farbe.

**dependencies:** M21
**priority:** P1

---

## M23 — R1: ANSI-Escape-Codes im Output bereinigen

**goal:** CLI-Output wird von ANSI-Escape-Sequenzen bereinigt bevor er im
`QPlainTextEdit` des `AutoRunScreen` erscheint.

**scope:**
- `src/bridge/cli_runner.py` — ANSI-Strip-Filter in der `_on_stdout`-Methode vor dem `output_line.emit()`-Aufruf

**constraints:**
- Regex einmalig als Modul-Konstante kompilieren: `re.compile(r'\x1b\[[0-9;]*[mGKHF]')`
- Nur ANSI-Codes entfernen, sonstiger Text unverändert.
- Gilt auch für `codex_runner.py` falls dort eigene Ausgabepfade existieren.

**acceptance criteria:**
- AC-M23-01: Keine sichtbaren Escape-Sequenzen im Output-Feld.
- AC-M23-02: Normaler Text bleibt unverändert.

**dependencies:** M19
**priority:** P2

---

## M24 — MilestonesScreen: Navigations-Buttons auf SetupScreen umstellen

**goal:** Die `MilestonesScreen`-Buttons "← Projektbrief ändern" und "← Boundaries ändern"
entfernen. Sie referenzieren Screens die nach M21 nicht mehr existieren. Ersatz durch
einen einzelnen "← Setup neu starten"-Button.

**scope:**
- `src/ui/screens/milestones_screen.py`:
  - Signals `back_to_projektbrief` und `back_to_boundaries` entfernen
  - Neues Signal `back_to_setup` hinzufügen
  - Beide Buttons durch "← Setup neu starten" ersetzen
- `src/ui/main_window.py`:
  - `_on_back_to_projektbrief_from_milestones()` und `_on_back_to_boundaries_from_milestones()` durch `_on_back_to_setup_from_milestones()` ersetzen
  - `_on_back_to_setup_from_milestones()`: archiviert Setup-Dateien, resettet State Machine, wechselt auf `"setup"`

**constraints:**
- "← Setup neu starten" archiviert bestehende Setup-Dateien (wie bisher `_archive_projektbrief_set()`).
- Nach dem Zurückwechseln ist der SetupScreen geleert (frische Konversation).

**acceptance criteria:**
- AC-M24-01: "← Projektbrief ändern" und "← Boundaries ändern" existieren nicht mehr.
- AC-M24-02: "← Setup neu starten" bringt den User zurück auf `SetupScreen`.
- AC-M24-03: Bestehende Setup-Dateien werden archiviert.
- AC-M24-04: SetupScreen ist nach dem Zurückwechseln geleert.

**dependencies:** M21
**priority:** P1

---

## M26 — Start-Screen: Hinweistext ergänzen

**goal:** Auf dem Start-Screen einen kurzen Hinweistext ergänzen, der dem User
kommuniziert dass nach der Pfadauswahl zunächst Modus und Eingabe-Modus
konfiguriert werden, bevor es zum KI-geführten Setup geht.

**scope:**
- `src/ui/screens/start_screen.py` — Hinweistext unterhalb des "Starte Projekt"-Buttons

**Vorgeschlagener Text:**
> "Nach der Pfadauswahl konfigurierst du Profil, Coder und Arbeitsmodus.
> Danach führt dich die KI durch Projektbrief und Boundaries."

**constraints:**
- Nur ein zusätzlicher `QLabel` — keine strukturellen Änderungen am Start-Screen.
- Stil: `color: #b9b9b9; font-size: 12px;`

**acceptance criteria:**
- AC-M26-01: Hinweistext ist auf dem Start-Screen sichtbar.
- AC-M26-02: Kein Layout-Bruch auf 1920×1080.

**dependencies:** M21
**priority:** P3

---

## Reihenfolge & Abhängigkeiten

```
M19 (PhaseScreens entfernen)
  └─> M20 (HumanDecision integrieren)
        └─> M21 (KI-Setup + Form-Screens entfernen)
              ├─> M22 (Graustufen-Theme)
              ├─> M24 (MilestonesScreen-Buttons)
              └─> M26 (Start-Screen Hinweistext, P3)

M19 └─> M23 (ANSI-Stripping, P2, unabhängig von M20+)
```

**Empfohlene Ausführungsreihenfolge:**
1. M19
2. M20
3. M21 + M24 (zusammen — M24 ist Bestandteil der M21-Änderungen an `milestones_screen.py`)
4. M22
5. M23 (kann parallel zu M22 erfolgen)
6. M26 (zuletzt, P3)
