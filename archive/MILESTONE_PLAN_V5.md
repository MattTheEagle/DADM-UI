version: 5
status: draft
date: 2026-03-30
basis: MILESTONE_PLAN_V4.md (M11–M14 umgesetzt)

---

# Milestone Plan V5 — Working-Screen Vereinheitlichung & UI-Polish

## Ziel

Messbarer Endzustand: Alle Arbeitsmodi (`Review`, `Auto Run`, `Analyze`) nutzen
technisch denselben Screen (Arbeitstitel: `Working`). Die sichtbaren Controls
hängen nur noch vom Modus ab. Der letzte KI-Output bleibt sichtbar, bis neuer
Output eintrifft. Die UI erhält ein neutrales Graustufen-Theme (ohne Blau als
primäre Flächenfarbe), bei unveränderten Button-Farbcodes.

---

## Carried-forward risks (aus V4)

| # | Beschreibung | Severity |
|---|---|---|
| R1 | ANSI-Escape-Codes im CLI-Output | low |

---

## Produktentscheidungen (für V5)

- Einheitlicher Screen-Name: `Working` (ersetzt den bisherigen separaten
  Auto-Run-Screen als Konzept).
- Human-Decision wird nicht mehr als eigener Screen benötigt, sondern als
  Eingabe im Working-Screen behandelt.
- Das Eingabefeld unter dem Output dient doppelt:
  1) Antworten auf KI-Fragen
  2) Human-Decision-Entscheidungen mit Notizen
- `Review` bleibt der explizit bestätigungsbasierte Modus.
- `Auto Run` bleibt der vollautomatische Modus ohne zusätzliche Freigabe-Buttons.
- `Analyze` = `Auto Run` + Analyseanzeigen.

---

## M15 — Working-Screen Konsolidierung

**goal:** Ein gemeinsamer Screen für `Review`, `Auto Run`, `Analyze`.

**scope:**
- `src/ui/screens/auto_run_screen.py` (Umbau zu `WorkingScreen` oder gleichwertig)
- `src/ui/screens/phase_screen.py` (aufgelöste Doppelverantwortung)
- `src/ui/main_window.py` (Routing, Sichtbarkeitslogik nach Modus)
- `src/ui/widgets/sidebar.py` (Navigation-Label später auf `Working` umstellen)

**constraints:**
- Für alle Modi immer sichtbar:
  - großes Output-Anzeigefenster
  - kleines beschreibbares Textfenster darunter
  - `Abort`-Button
  - `Doku`-Button
  - aktuelle Phase wird im Working-Screen angezeigt
  - `Abschicken`-Button am/unter Eingabefeld
- `Review` zusätzlich:
  - `Nächste Phase`-Button
  - im Monitor zusätzlich `Nächster Milestone`
- `Auto Run` zusätzlich: nichts
- `Analyze` zusätzlich:
  - Analyze-Panel sichtbar

**deliverables:**
- Ein konsolidierter `Working`-Screen mit mode-basierter Sichtbarkeit.
- Entfernter separater Human-Decision-Screen aus dem Standardfluss.
- Vereinfachtes Screen-Routing in `MainWindow`.

**acceptance criteria:**
- AC-M15-01: `Review`, `Auto Run`, `Analyze` laden denselben Screen-Typ.
- AC-M15-02: Alle gemeinsamen Controls in jedem Modus vorhanden.
- AC-M15-03: Nur in `Review` sind die manuellen Fortschritts-Buttons sichtbar.
- AC-M15-04: Human-Decision kann ohne Screenwechsel im Working-Screen abgegeben werden.

**dependencies:** V4
**priority:** P1

---

## M16 — Output-Persistenz im Working-Screen

**goal:** Letzter Output verschwindet nicht nach kurzer Zeit, sondern bleibt sichtbar,
bis der nächste KI-Output eintrifft.

**scope:**
- `src/ui/main_window.py`
- `src/ui/screens/*working*` (bzw. `auto_run_screen.py` nach Umbau)

**constraints:**
- Gilt für Auto-Run-Verhalten und Entwickler-Profil ebenso wie für alle Modi,
  sofern Output-Anzeige betroffen ist.
- `clear_output()` darf nur bei echtem Phasenstart oder explizitem Reset laufen,
  nicht auf Timer-Basis.

**deliverables:**
- Definierter Anzeige-Lifecycle: Keep-last-output-until-next-output.

**acceptance criteria:**
- AC-M16-01: Letzter KI-Output bleibt stabil sichtbar.
- AC-M16-02: Anzeige wird erst bei neuem KI-Output überschrieben/ergänzt.
- AC-M16-03: Bei Abort/Reset wird erwartungsgemäß geleert.

**dependencies:** M15
**priority:** P1

---

## M17 — Analyze-Erweiterung: Token-Verbrauch bei Phasenwechsel im Monitor

**goal:** Im Analyze-Modus wird beim Phasenwechsel zusätzlich im Monitor der
Token-Verbrauch seit Start ausgegeben.

**scope:**
- `src/ui/main_window.py` (Metrik-Tracking und Eintrag bei Übergang)
- `src/ui/screens/*working*` (Anzeigeintegration)

**constraints:**
- Nur im Modus `Analyze`.
- Ausgabeformat kurz und eindeutig, z.B.:
  `Token-Verbrauch seit Start: <wert|n/a>`

**deliverables:**
- Analyze-only Monitor-Eintrag zum kumulierten Tokenverbrauch.

**acceptance criteria:**
- AC-M17-01: Beim Phasenwechsel erscheint im Monitor die kumulierte Tokenzahl.
- AC-M17-02: Ohne parsebaren Wert wird `n/a` angezeigt statt Fehler.

**dependencies:** M15
**priority:** P2

---

## M18 — UI Polishing (Graustufen-Design)

**goal:** Entfernen der dominanten Blau-Optik, Einsatz abgestufter Grautöne,
Buttons behalten ihre bestehende Farblogik. Lesbarkeit überall sicherstellen.

**scope:**
- `src/ui/styles.py`
- `src/ui/main_window.py` (globales Stylesheet)
- Screen-spezifische Hardcoded-Farben in `src/ui/screens/*.py`
- Sidebar-Farbwerte

**constraints:**
- Hoher Kontrast für Text in allen Zuständen.
- Keine regressiven Lesbarkeitsverluste in Labels, Inputs, Headern, Statuszeilen.
- Button-Farben (`primary/success/danger`) bleiben funktional erkennbar.

**deliverables:**
- Konsistentes Graustufen-Theme für Flächen/Typografie/Rahmen.
- Bereinigte Hardcoded-Akzentfarben zugunsten zentraler Style-Konstanten.

**acceptance criteria:**
- AC-M18-01: Hauptflächen nutzen Graustufen statt Blauflächen.
- AC-M18-02: Text ist auf allen Screens klar lesbar.
- AC-M18-03: Button-Farbcodierung bleibt erhalten.

**dependencies:** M15
**priority:** P1

---

## Offene Entscheidung vor Abschluss (Pflicht)

- OQ-V5-01: Soll die linke Navigationsleiste vollständig entfallen?
  - Option A: Komplett entfernen (mehr Platz für Working-Screen)
  - Option B: Behalten, aber optisch reduziert

## Decision Checkpoint

- Die Entscheidung OQ-V5-01 wird bewusst **vor dem Start des letzten Milestones (M18)** erneut beim User abgefragt.
- Bis dahin bleibt der Plan in diesem Punkt offen; Abschluss erst nach expliziter User-Entscheidung.
- Zusätzlich erfolgt **vor M18** ein aktiver Reminder zu **R1 (ANSI-Escape-Codes im CLI-Output)**.

Der Milestone-Plan V5 bleibt bis zur Entscheidung auf `draft`.
