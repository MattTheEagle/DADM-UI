# Konkrete Umsetzung

## UI Changes

- Screens: Start, Modus, Milestone Setup, Aktuelle Phase, Dokumentation

- UI Design: bleibnt erhalten

- "Beende Workflow"-Button: jeder Screen außer Start

- "Dokumentation"-Button ersetzt Doku Button 

- State Machine Status wird angezeigt

### Screen-Design:

- Start: "Starte Projekt"-Button (klickbar nach Pfadauswahl), Pfadauswahl darunter, Schrift "Bitte wähle einen Ordner für dein Projekt aus"

- Modus: Auswahlmodi wie im aktuellen Projekt Analyze wird in Analyse umbenannt

- Milestone Setup: Anzeigefenster groß, Textfenster darunter klein, „Senden“-Button

- Aktuelle Phase: immer: Anzeigefeld für Output, Textfeld darunter, „Senden“, "Zeige Doku"-Button und "Beende Workflow"-Button

  - Zusätzlich im Review Modus: in jeder Phase "Output bestätigen" Button; in Monitor Phase: zeigt nach "Output  bestätigen" den Abschluss des Milestones und erlaubt den Wechsel zum nächsten Milestone oder Projektende

  - Zusätzlich im Analyse Modus: „Anzeigen für gesamter Tokenverbrauch, Gesamtlaufzeit, aaktuelle Phasenlaufzeit, aktuelle Milestone Laufzeit,  durchschnitliche Phasenlaufzeit für Discover, für Apply, für Deploy und für Monitor, durchschnittliche Milestone Laufzeit

- Doku: 4 Anzeigefelder "Phassen-Output" mit den Überschriften "Discover", "Apply", "Deploy" und "Monitor", Discover fenster oben links, apply fenster oben rechts, deploy fenster unten links, monitor Fenster untern rechts,  "Zurück zum Workflow"-Button

### angedachte Architektur

```
             \_ \_ \_ |  Repository     | \_ \_ \_   
            |      | /context/..     |      |  
            |      |                        |  
            |                               |  
     |  Codex CLI  |                  | User Interface |  
     |  Claude CLI |                        |  
            |                               |  
            |                               |  
            | \_ \_ \_ |  State Machine  |\_ \_ \_|                                     .                   | Prompt Builder  |
```

### Aktueller Workflow bei Klick:

- Starte Projekt: UI-Screen wechselt auf Modus, `/.claude/CLAUDE.md` `/.codex` und `/.dadm-main-framework` werden in ausgewählten Ordner kopiert

- Starte Setup: UI wechselt auf Milestone Setup, lade passend zu Modus Auswahl: `.codex/AGENTS.md` bei Coder Codex oder `.claude/CLAUDE.md` bei Coder Claude, starte `.dadm-main-framework/runtime/AI_BIOS`

- Beende Workflow:  UI-Screen wechselt auf Start

- Senden: Schickt Text von Eingabefeld an State Machine und Prompt Builder. Prompt Builder übergibt an KI

- Output bestätigen: UI sendet `PHASE\_OUTPUT\_APPROVED` an die State Machine und wechselt zur nächsten Phase, Prompt Builder schickt Startbefehl an KI für nächste Phase

- Zeige Doku: UI-Screen wechselt auf Doku

- Zurück zum Workflow: UI-Screen wechselt auf Screen der aktuell laufenden Phase

- Sende Entscheidung: /Projektordner/docs/decisions/human-decision-\[Milestone ID\]-\[Phase ID\].md wird erstellt, die State Machine kehrt mit `HUMAN\_DECISION\_SUBMITTED` in die laufende Phase zurück


### Arbeitsmodi Workflow

- Review: Jede Phase bedarf nach Output bestätuigung durch Mensch, kein Auto run

- Auto-Run und Analyse: Automatischer durchlauf der Phasen und Meilensteine, stioppe nur bei Human Decision Anzeige artefakt im Textzfenster


**State Machine Prompt builder**

**- Müssen erkennen wenn Milestone Plan gespeihert wird oder wenn Phase gewechselt wird**

### Ground Rules

- Trenne die UI klar vom Framework

- Sinnvolle Ergänzungen dürfen vorgeschlagen werden, brauchen aber die Zustimmung von einem Mensch

- Auf Lücken im Workflow oder der UI soll hingewiesen werden

- keine direkte kommunikation ü\#zwischen UI und KI

