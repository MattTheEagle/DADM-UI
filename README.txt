DAD-M Framework UI
==================

Grafische Oberfläche für das DAD-M Framework (Discover · Apply · Deploy · Monitor).
Steuert Claude Code durch den strukturierten Workflow eines Projekts.


VORAUSSETZUNGEN
---------------
- Python 3.11+
- PySide6 >= 6.5.0
- Claude Code CLI (claude) im PATH


INSTALLATION
------------
    pip install -r requirements.txt


STARTEN
-------
    python src/main.py


WORKFLOW
--------
1. Startbildschirm: Projektordner wählen
2. Projektbrief ausfüllen (Ziel, Technologie, Zeitrahmen, ...)
3. Boundaries festlegen (erlaubte Änderungen, verbotene Bereiche, ...)
4. Milestone-Plan generieren und bestätigen
5. Claude durchläuft automatisch die vier Phasen je Milestone:
   - DISCOVER  Bestandsaufnahme, Risiken, offene Fragen
   - APPLY     Design und Architektur, Akzeptanzkriterien
   - DEPLOY    Implementierung
   - MONITOR   Validierung und Abnahme
6. Output jeder Phase wird angezeigt, kann bearbeitet und bestätigt werden
7. Der bestätigte Output dient als Input für die nächste Phase


PROJEKTORDNER-STRUKTUR
-----------------------
Ein gewählter Projektordner wird vom Framework wie folgt befüllt:

  context/
    setup/
      projectbrief.md       Projektbrief
      boundaries.md         Boundaries
      milestone-plan.md     Generierter Milestone-Plan

  docs/
    decisions/
      M1-discover-output.md
      M1-apply-output.md
      M1-deploy-output.md
      M1-monitor-output.md
      ...                   (je Milestone und Phase)


QUELLCODE-STRUKTUR
------------------
  src/
    main.py                 Einstiegspunkt
    state_machine.py        Workflow-Zustandsmaschine
    bridge/
      cli_runner.py         Startet claude als Subprocess
      prompt_builder.py     Baut Prompts aus Kontext-Dateien
    ui/
      main_window.py        Hauptfenster, Screen-Routing
      styles.py             Zentrale UI-Styles (Catppuccin Mocha)
      screens/
        start_screen.py
        projektbrief_screen.py
        boundaries_screen.py
        milestones_screen.py
        phase_screen.py     Wiederverwendbar für alle 4 Phasen
        doku_screen.py      4-Quadranten-Übersicht aller Outputs
      widgets/
        sidebar.py
        form_screen.py      Basisklasse für Formular-Screens
        human_decision_dialog.py
