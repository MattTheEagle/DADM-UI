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
- Discover, Apply, Deploy & Apply: Anzeigefelder "Input" und "Output", "Input freigeben"-Button, "Output bestätigen"-Button
- Monitor: Schrift "Beendet Milestone" unter "Output freigeben"-Button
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

### Buttontrigger bei Klick:

- Starte Projekt: erstellt Ordner /Projektordner/context, UI-Screen wechselt auf Projektbrief, `StartProject` wird an State Machine gesendet, State Machine setzt`SetupPending` 
- Beende Workflow:  UI-Screen wechselt auf Start
- Boundaries festlegen: erstellt Ordner /Projektordner/context/setup, UI speichert Fragen und Antworten von Projektbrief Screen in projectbrief.md in /Projektordner/context/setup, UI-Screen wechselt auf Boundaries
- Erstelle Milestone Plan: UI speichert Fragen und Antworten von Projektbrief Screen in projectbrief.md in /Projektordner/context/setup, wenn projectbrief.md fertig erstellt und gespeichert wurde: UI sendet Status `SetupComplete` an Statemachine, Statemachine sendet `StartBootstrap` an KI, UI-Screen wechselt auf Milestones
- Projektbrief ändern: Ordner /Projektordner/archive wird falls nicht vorhanden erstellt, projectbrief.md und boundaries.md werden nach /archive verschoben, UI-Screen wechselt auf Projektbrief
- Boundaries ändern: Ordner /Projektordner/archive wird falls nicht vorhanden erstellt, boundaries.md werden nach /archive verschoben, UI-Screen wechselt auf Boundaries
- Plan bestätigen: UI sendet `PlanReviewClear` oder `PlanChange` an State Machine, State Machine sendet `StartWorkflow` oder `PlanChange` an KI, UI-Screen wechselt auf Discover
- Input freigeben: UI sendet `[Phase]InputClear` an State Machine, State Machine sendent `Start[Phase]` an KI
- Output bestätigen: UI sendet `[Phase]OutputClear`an State Machine, State Machine sendent `End[Phase]` an KI, UI-Screen wechselt zum nächsten Screen laut Index
- Zeige Doku: UI-Screen wechselt auf Doku
- Zurück zum Workflow: UI-Screen wechselt auf Screen der aktuell laufenden Phase
- Sende Entscheidung: /Projektordner/docs/decisions/human-decision-[Milestone ID]-[Phase ID].md wird erstellt, KI sends `DecisionClear` an State Machine, State Machine sendet `DecisionClear` an KI

### State Machine States

`StartProject`- Wird bei Start von UI an State Machine gesendet zum Funktionstest
`SetupPending`- dient zur Überprüfung der Funktion des Programms, wenn 60s nach `StartProject` nicht `SetupPending` gestezt wird schreibt UI Fehlermeldung "State Machine Offline"
`SetupComplete` - Setup Steps completed
`StartBootstrap`- Auftrag an KI bootstrap.md zu laden und den DAD-M Anweisungen strikt zu folgen
`PlanPending` - Status der Statemachine von Beginn der Milestone Plan Erstellung bis Fertigstellung
`PlanReview` - KI hat Milestone Plan gespeichert, Mitteilung für UI zum lesen des Plans
`PlanReviewClear` - Mitteilung von UI keine Planänderung
`PlanChange` - Mitteilung von UI das Plan geändert wurde, Auftrag an KI Neuen Plan zu überprüfen
`PlanChangeClear`- Mitteilung von UI das Planänderung zur Kenntnis genommen wurde und mit Scope, Boundaries und Policies vereinbar ist
`PlanChangeBlock` - Mitteilung von KI dass geändeter Plan gegen Scope/Boundaries/Policies verstößt, Human Decision Artefakt wird geschrieben und Decision erzwungen
`StartWorkflow` - Auftrag an KI mit Discover M1 zu beginnen
`[Phase]Pending` - [Phase] wird gerade von KI durchlaufen
`[Phase]InputCheck` - [Phase]Input wird in UI angezeigt
`[Phase]InputClear` - [Phase]Input wurde freigegeben
`[Phase]OutputCheck` - [Phase]Output wird in UI angezeigt
`[Phase]OutputClear` - [Phase]Output wurde freigegeben
`Start[Phase]`- Auftrag an KI [Phase]Input zu benutzen um aktuelle Phase zu starten
`End[Phase]`- Auftrag an KI [Phase]Output zu benutzen um aktuelle Phase zu beenden und daraus Input Prompt von der nächsten Phase zu starten
`EndWorklow`- der Workflow ist zuende, kommt nach Discover M1 oder wenn User über UI den Workflow abbricht
`DecisionPending`- Human Decision wird erwartet, wird gesetzt wenn KI Human Decision Artifakr abgespeichert hat, Latest Artefakt wir von UI in PopUp angezeigt
`DecisionClear`- Human Decison ist passiert und abgespeichert, wird von UI über State Machine als Auftrag an KI überreicht Artefakt mit getroffener Entscheidung einzulesen 
`ConnectionTimeout` Wird von StateMachine gesetzt wenn KI über 5 Minuten zur Antzwort brauch

### Ground Rules

- Trenne die UI klar vom Framework
- Überprüfe ob in /.main-framework States genannt werden die dieselbe Funktion haben oder annäherend ähnliche Funktion besizzen wie die in diesem Plan erwähnte. Falls ja ändere den Namen der hier erwähnten States auf die bereits vorhandenen
- [Phase] Erwähnungen sind Platzhalter-Variablen und bedeuten dass dort jeweils die aktuelle Phase einzusetzen ist
- Sinnvolle Ergänzungen dürfen vorgeschlagen werden, brauchen aber die Zustimmung von einem Mensch
- Auf Lücken im Workflow oder der UI soll hingewiesen werden


