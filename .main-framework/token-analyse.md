# Token-Analyse: DAD-M Framework

## Kritische Ursachen

### 1. Kaskadierende Phasenausgaben (O(n) Kontextwachstum)
Jede Phasenausgabe wird zur Eingabe der nächsten — und das summiert sich über Meilensteine hinweg:
- M1 Monitor fließt in M2 Discover ein
- M2 Monitor fließt in M3 Discover ein
- Der Kontext **schrumpft nie** — er wächst nur

Ab M3 wird bei jedem Aufruf der vollständige Output von M1+M2 geladen. Definiert in [bootstrap.md](framework/core/bootstrap.md) (Schritte 3–6) und [milestones.md](framework/core/milestones.md).

### 2. Keine Zusammenfassung oder Komprimierung
Laut [deliverables.md](framework/templates/deliverables.md) und [phases.md](framework/core/phases.md) sind Artefakte **unveränderlich und werden nie komprimiert**. Das Framework vermeidet bewusst die Nutzung des Gesprächsverlaufs — daher wird jedes Artefakt jedes Mal vollständig neu eingefügt.

### 3. Rework-Schleifen multiplizieren die Modulausführung
Laut [rework-and-escalation.md](governance/policies/rework-and-escalation.md): bis zu 2 Versuche pro Fund, wobei jedes Mal die vollständige Modulprüfung gegen alle Phasenartefakte erneut läuft. Mit mehreren Funden und dem Standard-Modulprofil eskaliert das schnell.

---

## Hohe Auswirkung

### 4. Modulauswertung pro Phase
[modules.md](framework/core/modules.md) + [governance-matrix.md](governance/policies/governance-matrix.md): jeder der ~10 Prüfbereiche läuft unabhängig, lädt alle Phasenartefakte und jeder Fund löst eine Governance-Matrix-Abfrage gegen `severity-policy.yaml` aus. Nichts davon wird gebündelt.

### 5. Bootstrap-Kontextladen
[bootstrap.md](framework/core/bootstrap.md) + [AI_CONTEXT.md](AI_CONTEXT.md) + alle Templates werden beim Setup geladen und durchgehend referenziert. Die 7-schrittigen Prompt-Ketten sind sequenziell, nicht gebündelt.

### 6. Human-Decision-Artefakte
[human-decision-record.md](framework/templates/human-decision-record.md): 6 verpflichtende Auslösebedingungen erstellen je ein unveränderliches Artefakt mit vollständigen Belegnachweisen — diese werden in alle nachfolgenden Phasen mitgeschleppt.

---

## Design-Lücken (keine Gegenmaßnahmen vorhanden)
- Kein Token-Budget irgendwo definiert
- Kein Caching für wiederholte Governance-Abfragen oder Modulfunde
- Keine Strategie zur Artefakt-Komprimierung (z. B. abgeschlossene Meilensteine zusammenfassen)
- Sequenzielle Prompt-Verkettung durchgehend angenommen — kein Batching

---

## Empfohlene Maßnahmen

| Maßnahme | Wirkung | Wo |
|----------|---------|-----|
| Abgeschlossene Meilenstein-Outputs zusammenfassen, bevor sie in den nächsten Discover einfließen | **Kritisch** | [bootstrap.md](framework/core/bootstrap.md) Schritt 6 |
| Modulfunde per Artefakt-Hash cachen | Hoch | [modules.md](framework/core/modules.md) |
| Decision-Log-Einträge nach Meilensteinabschluss komprimieren | Hoch | [deliverables.md](framework/templates/deliverables.md) |
| Modulauswertungen in einem einzigen Durchlauf bündeln | Mittel | [modules.md](framework/core/modules.md) |

Der **größte Hebel** ist Maßnahme Nr. 1 — das Komprimieren oder Zusammenfassen vorheriger Meilenstein-Outputs, bevor sie in das nächste Meilenstein-Kontextfenster kaskadieren. Aktuell gibt es null Komprimierung, sodass ein Projekt mit 5 Meilensteinen bei M5 Discover viermal so viel Kontext lädt wie bei M1.
