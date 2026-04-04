version: 3
status: draft
date: 2026-04-01
basis: context/ui-plan.md + user refinement (repo scan first, smaller milestones)

# Milestone Plan V3

## M1 - Bestandsaufnahme Bestehender Codebasis

- goal: Das aktuelle Repository systematisch scannen und jedes relevante Modul in `weiterverwenden`, `umschreiben` oder `loeschen` einordnen.
- scope:
  - Inventar von UI-Screens, State-Machine-Integration, Prompt-Builder-Anbindung und Setup-Logik.
  - Klassifizierung je Datei/Modul: weiterverwenden, umschreiben, loeschen.
  - Erfassung technischer Gruende und Risiken pro Klassifizierung.
- constraints:
  - Keine Codeaenderungen in diesem Meilenstein.
  - Nur faktenbasierte Ist-Analyse, kein Loesungsdesign.
- deliverables:
  - Scan-Artefakt mit Tabelle: `pfad`, `entscheidung`, `begruendung`, `risiko`.
  - Priorisierte Liste der Umschreibungs- und Loeschkandidaten.
- acceptance criteria:
  - Alle zentralen Workflow-Bereiche sind im Scan enthalten.
  - Jede gelistete Datei hat genau eine Klassifizierung.
  - Fuer alle `umschreiben`/`loeschen`-Eintraege liegt eine technische Begruendung vor.
- risks and assumptions:
  - medium: Versteckte Laufzeitkopplungen koennen bei falscher Loeschklassifikation uebersehen werden.
  - assumption: Aktueller Stand im Repo repraesentiert den Ziel-Startpunkt.
- dependencies: none
- priority: P1

## M2 - Startscreen und Projektstart-Guard

- goal: Startscreen mit valider Pfadauswahl und kontrolliertem Einstieg stabil umsetzen.
- scope:
  - Text `Bitte waehle einen Ordner fuer dein Projekt aus`.
  - `Starte Projekt` erst nach gueltiger Pfadauswahl klickbar.
  - Wechsel von Start zu Modus-Screen.
- constraints:
  - Bestehendes UI-Design bleibt erhalten.
  - Keine Setup-Kopiervorgaenge in diesem Meilenstein.
- deliverables:
  - Angepasster Startscreen inkl. Validierungslogik.
- acceptance criteria:
  - Ohne Ordnerwahl bleibt `Starte Projekt` deaktiviert.
  - Mit gueltiger Ordnerwahl funktioniert der Wechsel auf Modus.
- risks and assumptions:
  - low: Unterschiedliche Pfadformate je OS koennen Validierung beeinflussen.
  - assumption: Ordnerauswahl-Komponente ist bereits vorhanden.
- dependencies: M1
- priority: P1

## M3 - Modus-Screen und Modusbenennung

- goal: Modusauswahl konsistent machen und `Analyze` in `Analyse` umbenennen.
- scope:
  - UI-Labels und Auswahlwerte fuer Review, Auto-Run, Analyse.
  - Persistieren des gewaehlten Modus in den Workflow-Status.
- constraints:
  - Noch keine modusabhaengigen Transition-Guards.
- deliverables:
  - Korrigierter Modus-Screen und gespeicherter Moduszustand.
- acceptance criteria:
  - `Analyse` wird in UI und internem Zustand konsistent genutzt.
  - Modus bleibt nach Screenwechsel erhalten.
- risks and assumptions:
  - low: Altwerte (`Analyze`) koennen in bestehender Logik nachwirken.
  - assumption: Ein zentraler App-State fuer Modus existiert.
- dependencies: M2
- priority: P1

## M4 - Basis-Navigation und Workflow-Abbruch

- goal: Verlaessliche Navigation zwischen Kernscreens inklusive globalem `Beende Workflow`.
- scope:
  - Screens: Modus, Milestone Setup, Aktuelle Phase, Dokumentation.
  - `Beende Workflow` auf allen Screens ausser Start.
  - Ruecksprung auf Start bei Workflow-Ende.
- constraints:
  - Keine Event-Vertragsaenderungen in diesem Schritt.
- deliverables:
  - Einheitlicher Navigationsfluss fuer alle genannten Wege.
- acceptance criteria:
  - `Beende Workflow` ist auf allen Nicht-Start-Screens sichtbar.
  - Klick auf `Beende Workflow` bringt den Nutzer immer zum Startscreen.
- risks and assumptions:
  - medium: Mehrfache Navigationstrigger koennen Doppelwechsel ausloesen.
  - assumption: Zentrale Navigation-API ist verfuegbar.
- dependencies: M3
- priority: P1

## M5 - Milestone-Setup UI und Setup-Trigger

- goal: Milestone-Setup-Screen und Start des Setup-Ablaufs sauber bereitstellen.
- scope:
  - Grosses Ausgabefeld, kleines Eingabefeld, `Senden`-Button.
  - `Starte Setup`-Flow aus Modus-Screen in den Setup-Screen.
- constraints:
  - Noch keine Dateikopie und kein Runtime-Start.
- deliverables:
  - Funktionsfaehiger Milestone-Setup-Screen inkl. Senden-Aktion.
- acceptance criteria:
  - UI-Struktur entspricht der Vorgabe aus `ui-plan.md`.
  - Eingaben koennen ueber `Senden` an den naechsten Verarbeitungsschritt uebergeben werden.
- risks and assumptions:
  - low: Uneinheitliche Feldgroessen je Aufloesung.
  - assumption: Bestehendes Widget-Set unterstuetzt die benoetigten Layouts.
- dependencies: M4
- priority: P1

## M6 - Projektordner-Setup und Runtime-Initialisierung

- goal: Kopierlogik fuer Projektstart und Start von `AI_BIOS` robust umsetzen.
- scope:
  - Kopieren von `/.claude/CLAUDE.md`, `/.codex`, `/.dadm-main-framework` in Zielordner.
  - Laden von `.codex/AGENTS.md` oder `.claude/CLAUDE.md` je Coder-Modus.
  - Start von `.dadm-main-framework/runtime/AI_BIOS`.
- constraints:
  - Fehlerrobuste Dateisystembehandlung (Rechte, vorhandene Dateien, ungueltige Pfade).
- deliverables:
  - Setup-Engine fuer Kopiervorgaenge und Runtime-Start mit Fehlerrueckgaben.
- acceptance criteria:
  - Alle benoetigten Artefakte werden im Zielordner bereitgestellt oder es gibt eine klare Fehlermeldung.
  - Runtime-Start von `AI_BIOS` ist fuer den Nutzer nachvollziehbar.
- risks and assumptions:
  - high: Ueberschreiben bestehender Zielinhalte.
  - medium: Plattformunterschiede in Dateirechten.
  - assumption: Zielordner ist beschreibbar.
- dependencies: M5
- priority: P1

## M7 - Event-Vertrag UI <-> State Machine <-> Prompt Builder

- goal: Verbindlichen Event-Vertrag fuer `Senden`, `PHASE_OUTPUT_APPROVED` und `HUMAN_DECISION_SUBMITTED` herstellen.
- scope:
  - Definierte Event-Namen, Payloads, Vorbedingungen und Nachbedingungen.
  - Erkennung `Milestone-Plan gespeichert` und `Phase gewechselt` im Prompt Builder.
  - Keine direkte UI<->KI-Kommunikation.
- constraints:
  - Rueckwaertskompatible Einfuehrung, falls Alt-Events existieren.
- deliverables:
  - Event-Vertragsdokument + Implementierung in den beteiligten Modulen.
- acceptance criteria:
  - Jeder Button feuert genau ein korrektes Event mit validem Payload.
  - Prompt Builder reagiert auf Plan-Speicherung und Phasenwechsel deterministisch.
- risks and assumptions:
  - high: Doppelte Event-Zustellung startet falsche Folgezustaende.
  - medium: Fehlende Payload-Validierung erzeugt inkonsistente Stati.
  - assumption: Event-Dispatcher kann idempotent absichern.
- dependencies: M6
- priority: P1

## M8 - Review-Modus Freigabefluss

- goal: Menschliche Freigabe pro Phase im Review-Modus korrekt erzwingen.
- scope:
  - `Output bestaetigen` in jeder Phase.
  - In Monitor: nach Bestaetigung Milestone-Abschluss und Auswahl `naechster Milestone` oder `Projektende`.
- constraints:
  - Kein stiller Auto-Fortschritt im Review-Modus.
- deliverables:
  - Review-spezifische Transition-Guards und UI-Aktionen.
- acceptance criteria:
  - Ohne `Output bestaetigen` kein Phasenwechsel.
  - Monitor-Abschluss bietet beide Endoptionen korrekt an.
- risks and assumptions:
  - medium: Guard-Luecken koennen Freigaben umgehen.
  - assumption: Phasenstatus ist jederzeit eindeutig verfuegbar.
- dependencies: M7
- priority: P1

## M9 - Auto-Run/Analyse Durchlaufsteuerung

- goal: Vollautomatischen Phasen- und Milestone-Durchlauf fuer Auto-Run/Analyse mit Stop bei Human Decision umsetzen.
- scope:
  - Automatische Folgephase nach erfolgreichem Output.
  - Globale Unterbrechung bei Human-Decision-Trigger.
- constraints:
  - Review-Modus-Verhalten darf nicht regressieren.
- deliverables:
  - Auto-Run- und Analyse-spezifische Steuerlogik.
- acceptance criteria:
  - Durchlauf stoppt nur bei Human Decision oder Projektende.
  - Kein mehrfaches Triggern derselben Phase.
- risks and assumptions:
  - high: Race Conditions bei parallelen Events.
  - assumption: State Machine bietet atomare Transitionen.
- dependencies: M8
- priority: P1

## M10 - Aktuelle-Phase-Screen und Statusanzeige

- goal: Screen `Aktuelle Phase` mit stabilem Input/Output-Loop und sichtbarem State-Machine-Status finalisieren.
- scope:
  - Anzeigefeld fuer Output, Textfeld, `Senden`, `Zeige Doku`, `Beende Workflow`.
  - Laufende Anzeige des aktuellen State-Machine-Status.
- constraints:
  - Keine Ausweitung des Event-Vertrags ausserhalb M7.
- deliverables:
  - Voll funktionsfaehiger Aktuelle-Phase-Screen.
- acceptance criteria:
  - Statusanzeige aktualisiert sich bei jedem Phasenwechsel.
  - `Zeige Doku` oeffnet Doku-Screen ohne Statusverlust.
- risks and assumptions:
  - medium: UI-Refresh-Timing kann veraltete Stati anzeigen.
  - assumption: Statusdaten liegen reaktiv oder pollbar vor.
- dependencies: M9
- priority: P1

## M11 - Doku-Screen und Ruecknavigation

- goal: Dokumentationsansicht mit vier Phasenfeldern und sauberer Rueckkehr in den Workflow bereitstellen.
- scope:
  - 2x2-Layout mit `Discover`, `Apply`, `Deploy`, `Monitor`.
  - `Zurueck zum Workflow` zur aktuell laufenden Phase.
- constraints:
  - Keine Veraenderung am fachlichen Inhalt der Phase-Outputs.
- deliverables:
  - Doku-Screen inkl. Datenbindung je Phase.
- acceptance criteria:
  - Alle vier Felder zeigen jeweils den korrekten Phasen-Output.
  - Ruecknavigation landet konsistent in der aktiven Phase.
- risks and assumptions:
  - low: Layout-Ueberlauf auf kleinen Displays.
  - assumption: Phase-Outputs sind getrennt gespeichert.
- dependencies: M10
- priority: P2

## M12 - Analysemetriken und Laufzeitkennzahlen

- goal: Analysemodus mit allen geforderten Kennzahlen fertigstellen.
- scope:
  - Gesamt-Tokenverbrauch, Gesamtlaufzeit, aktuelle Phasenlaufzeit, aktuelle Milestone-Laufzeit.
  - Durchschnittswerte fuer Discover, Apply, Deploy, Monitor sowie Milestones.
- constraints:
  - Berechnung darf den Workflow nicht blockieren.
- deliverables:
  - Metrik-Erfassung, Aggregation und Anzeige im Analysemodus.
- acceptance criteria:
  - Alle Kennzahlen aktualisieren sich waehrend der Laufzeit nachvollziehbar.
  - Kennzahlen bleiben zwischen Screenwechseln konsistent.
- risks and assumptions:
  - medium: Unklare Zeitgrenzen bei Pausen/Retry verfremden Durchschnittswerte.
  - assumption: Token- und Timing-Daten sind pro Ereignis verfuegbar.
- dependencies: M11
- priority: P2
