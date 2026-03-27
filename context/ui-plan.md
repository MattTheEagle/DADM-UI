# UI-Plan

## Ziel

Die UI steuert einen DAD-M-Workflow, ohne das Framework selbst zu duplizieren.
Sie zeigt den aktuellen Stand, sammelt menschliche Freigaben ein und schreibt die
erforderlichen Artefakte in den Projektordner.

## Grundregeln

- UI, State Machine und Framework bleiben klar getrennt.
- Die kanonischen Workflow-Zustaende kommen aus `.main-framework`.
- DAD-M-Phasen werden nicht umbenannt: `DISCOVER`, `APPLY`, `DEPLOY`, `MONITOR`.
- Der Pause-Zustand fuer menschliche Entscheidungen heisst `AWAITING_HUMAN`.
- Platzhalter wie `[Phase]` meinen immer die aktuell aktive Phase.
- Sinnvolle Erweiterungen brauchen vor Umsetzung eine menschliche Freigabe.

## Screens

- `Start`
- `Projektbrief`
- `Boundaries`
- `Milestones`
- `Discover`
- `Apply`
- `Deploy`
- `Monitor`
- `Doku`
- `Human Decision` als Popup

## UI-Must-Haves

- dunkler Hintergrund, helle Schrift, Titel `DAD-M Framework`
- linker Index mit Hervorhebung der aktuellen Phase
- sichtbarer aktueller Workflow-Zustand
- `Beende Workflow` auf allen Screens ausser `Start`
- `Zeige Doku` in `Discover`, `Apply`, `Deploy`, `Monitor`

## Screen-Inhalt

### Start

- Ordnerauswahl
- Hinweis: `Bitte waehle einen Ordner fuer dein Projekt aus`
- `Starte Projekt` ist erst nach Pfadauswahl klickbar

### Projektbrief

- Pflichtfelder fuer Setup-Schritt 1
- Hinweis auf optionalen Zusatzkontext in `context/*.md`
- `Boundaries festlegen` erscheint erst, wenn alle Pflichtfelder gefuellt sind

### Boundaries

- Pflichtfelder fuer Setup-Schritt 2
- `Erstelle Milestone Plan` erscheint erst, wenn alle Pflichtfelder gefuellt sind

### Milestones

- editierbares Feld fuer den Milestone-Plan
- Buttons: `Plan aendern`, `Plan bestaetigen`, `Projektbrief aendern`, `Boundaries aendern`

### Discover / Apply / Deploy / Monitor

- Anzeige fuer `Input`
- Anzeige fuer `Output`
- `Input freigeben`
- `Output bestaetigen`

### Monitor

- zusaetzlicher Hinweis: `Beendet Milestone`

### Doku

- vier Bereiche fuer `Discover`, `Apply`, `Deploy`, `Monitor`
- je Bereich Anzeige von `Input` und `Output`
- `Zurueck zum Workflow`

### Human Decision

- Anzeige des zuletzt erzeugten Human-Decision-Artefakts
- Eingabefeld fuer die Entscheidung
- Button `Sende Entscheidung`

## Dateisystem-Aktionen

### Projektstart


- `context/` wird angelegt, falls nicht vorhanden
- UI wechselt auf `Projektbrief`

### Setup speichern

- `context/setup/projectbrief.md` wird aus dem Projektbrief erzeugt
- `context/setup/boundaries.md` wird aus dem Boundaries-Screen erzeugt

### Setup aendern

- `archive/` wird angelegt, falls nicht vorhanden
- beim Aendern des Projektbriefs werden `projectbrief.md`, `boundaries.md` und der Milestone-Plan archiviert
- beim Aendern der Boundaries werden `boundaries.md` und der Milestone-Plan archiviert

### Human Decision

- Datei: `docs/decisions/human-decision-[milestone-id]-[phase].md`
- nach Speichern wird die Entscheidung an die State Machine weitergereicht

### Workflow beenden

- der aktuelle Lauf wird sauber beendet
- das Projektgeruest bleibt erhalten
- UI kehrt zu `Start` zurueck

## Architektur

```text
Repository <-> UI <-> State Machine <-> AI Runtime
```

- Die UI rendert Screens und schreibt Dateien.
- Die State Machine verwaltet Status und Uebergaenge.
- Die AI Runtime arbeitet nach den Regeln in `.main-framework`.

## Zustandsmodell

### Kanonische Workflow-Zustaende

Diese Zustaende sollen direkt an DAD-M angelehnt sein:

- `SETUP`
- `PLAN_REVIEW`
- `DISCOVER`
- `APPLY`
- `DEPLOY`
- `MONITOR`
- `COMPLETED`
- `AWAITING_HUMAN`
- `CONNECTION_TIMEOUT`

### UI-/System-Events

Diese Events loesen Uebergaenge aus:

- `START_PROJECT`
- `SETUP_COMPLETED`
- `PLAN_READY`
- `PLAN_REVISION_REQUESTED`
- `PLAN_APPROVED`
- `PHASE_INPUT_READY`
- `PHASE_INPUT_APPROVED`
- `PHASE_OUTPUT_READY`
- `PHASE_OUTPUT_APPROVED`
- `HUMAN_DECISION_REQUIRED`
- `HUMAN_DECISION_SUBMITTED`
- `ABORT_WORKFLOW`
- `TIMEOUT`

## Button-Logik

- `Starte Projekt`: startet Setup und setzt Zustand auf `SETUP`
- `Boundaries festlegen`: speichert `projectbrief.md` und wechselt zu `Boundaries`
- `Erstelle Milestone Plan`: speichert `boundaries.md`, meldet `SETUP_COMPLETED`, startet Bootstrap und wechselt zu `Milestones`
- `Projektbrief aendern`: archiviert Setup-Artefakte und kehrt zu `Projektbrief` zurueck
- `Boundaries aendern`: archiviert betroffene Artefakte und kehrt zu `Boundaries` zurueck
- `Plan aendern`: meldet `PLAN_REVISION_REQUESTED`
- `Plan bestaetigen`: meldet `PLAN_APPROVED` und startet `DISCOVER`
- `Input freigeben`: meldet `PHASE_INPUT_APPROVED`
- `Output bestaetigen`: meldet `PHASE_OUTPUT_APPROVED` und wechselt zur naechsten Phase
- nach `MONITOR` startet die UI direkt den naechsten Milestone, falls einer im Plan offen ist
- `Zeige Doku`: wechselt auf `Doku`
- `Zurueck zum Workflow`: wechselt zum aktiven Workflow-Screen
- `Sende Entscheidung`: speichert das Human-Decision-Artefakt und meldet `HUMAN_DECISION_SUBMITTED`
- `Beende Workflow`: meldet `ABORT_WORKFLOW` und setzt die UI zurueck

## Festgelegte Produktentscheidungen

- `Beende Workflow` stoppt nur den aktuellen Lauf; das Scaffold bleibt erhalten.
- Nach `MONITOR` stoppt die UI auf einem Review/Completion Screen
- Die `Doku` ist read-only.
