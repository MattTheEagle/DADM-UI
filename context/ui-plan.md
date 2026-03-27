# Konkrete Umsetzung

## UI Must-Haves

- Screens: Start, Projektbrief, Boundaries, Milestones, Discover, Apply, Deploy, Monitor, Doku
- PopUp-Screen: Human Decision
- UI Hintergrund dunkel, helle Schrift "DAD-M Framework"
- Index: links, aktuelle Phase gehighlightet
- "Beende Workflow"-Button: jeder Screen außer Start
- "Zeige Doku"-Button in den Fenstern Discover, Apply, Deploy, Monitor
- State Machine State wird angezeigt

### Screen-Design:

- Start: "Starte Projekt"-Button (klickbar nach Pfadauswahl), Pfadauswahl darunter, Schrift "Bitte wähle einen Ordner für dein Projekt aus"; 
- Projektbrief: Pflicht-Textfelder zum beantworten der Phase 1 Setup Fragen, Schrift darunter "Wenn bereits ausgearbeitete Ideen oder Pläne vorhanden sind können diese in einer Markdowndatei in Projektordner/context als Kontext hinterlegt werden", nach Ausfüllen aller Textfelder erscheint "Boundaries festlegen" Button 
- Boundaries: Pflicht-Textfelder zum beantworten der Phase 2 Setup Fragen, nach Ausfüllen aller Textfelder erscheint "Erstelle Milestone Plan"-Button
- Milestones: editierbares Textfeld für Milestones Plan, "Plan ändern"-Button "Plan bestätigen"-Button, "Projektbrief ändern" Button, "Boundaries ändern"-Button 
- Discover, Apply, Deploy und Monitor: Anzeigefelder für Output, "Output bestätigen"-Button, "Zeige Doku"-Button und "Beende Workflow"-Button
- Monitor: zeigt nach "Output bestätigen" den Abschluss des Milestones und erlaubt den Wechsel zum nächsten Milestone oder Projektende
- Doku: 4x2 Dropdown-Anzeigefelder "Input" und "Output" mit den Überschriften "Discover", "Apply", "Deploy" und "Monitor",  "Zurück zum Workflow"-Button
- Human Decision: PopUp Screen: Anzeigefeld für Human Decision Record, Eingabefeld für Human Decision einzutragen, Button "Sende Entscheidung"


### angedachte Architektur


                 _ _ _ |  Repository     | _ _ _ 
                |      | /context/..     |      |
                |      |                        |
                |                               |
         |   VS Code   |                  | User Interface |
         | Claude Code |                        |
                |                               |
                |                               |
                | _ _ _ |  State Machine  |_ _ _|

### Aktueller Workflow bei Klick:

- Starte Projekt: UI-Screen wechselt auf Projektbrief
- Beende Workflow:  UI-Screen wechselt auf Start
- Boundaries festlegen: erstellt Ordner /Projektordner/context/setup, UI speichert Fragen und Antworten von Projektbrief Screen in projectbrief.md in /Projektordner/context/setup, UI-Screen wechselt auf Boundaries
- Erstelle Milestone Plan: UI speichert Boundaries, sendet `SETUP_COMPLETED` an die State Machine und wechselt auf Milestones
- Projektbrief ändern: Ordner /Projektordner/archive wird falls nicht vorhanden erstellt, projectbrief.md und boundaries.md werden nach /archive verschoben, UI-Screen wechselt auf Projektbrief
- Boundaries ändern: Ordner /Projektordner/archive wird falls nicht vorhanden erstellt, boundaries.md werden nach /archive verschoben, UI-Screen wechselt auf Boundaries
- Milestone Plan generieren: UI startet die CLI mit dem PLAN-Prompt und lädt den generierten Text in den Milestones-Screen
- Plan bestätigen: UI speichert den Plan, sendet `PLAN_APPROVED` an die State Machine und wechselt auf Discover
- Output bestätigen: UI sendet `PHASE_OUTPUT_APPROVED` an die State Machine und wechselt zur nächsten Phase
- Zeige Doku: UI-Screen wechselt auf Doku
- Zurück zum Workflow: UI-Screen wechselt auf Screen der aktuell laufenden Phase
- Sende Entscheidung: /Projektordner/docs/decisions/human-decision-[Milestone ID]-[Phase ID].md wird erstellt, die State Machine kehrt mit `HUMAN_DECISION_SUBMITTED` in die laufende Phase zurück

### Aktuelle State Machine

`SETUP` - Setup-Screens sind aktiv
`PLAN_REVIEW` - Milestone-Plan wird angezeigt und bearbeitet
`DISCOVER` - Discover-Phase läuft
`APPLY` - Apply-Phase läuft
`DEPLOY` - Deploy-Phase läuft
`MONITOR` - Monitor-Phase läuft
`AWAITING_HUMAN` - modale Human-Decision ist offen
`COMPLETED` - Workflow ist abgeschlossen

### Ground Rules

- Trenne die UI klar vom Framework
- Überprüfe ob in /.main-framework States genannt werden die dieselbe Funktion haben oder annäherend ähnliche Funktion besizzen wie die in diesem Plan erwähnte. Falls ja ändere den Namen der hier erwähnten States auf die bereits vorhandenen
- [Phase] Erwähnungen sind Platzhalter-Variablen und bedeuten dass dort jeweils die aktuelle Phase einzusetzen ist
- Sinnvolle Ergänzungen dürfen vorgeschlagen werden, brauchen aber die Zustimmung von einem Mensch
- Auf Lücken im Workflow oder der UI soll hingewiesen werden

