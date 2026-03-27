# Deploy Input Prompt — Token-Optimierung

Dieses Dokument ist der operative Eingabe-Prompt für die Deploy-Phase des Meilensteins
**Token-Optimierung**. Er wird nach Abschluss der Apply-Phase ausgeführt.

---

## Prompt

```text
ROLLE
Du bist ein Implementierungs-AI im DAD-M-Framework. Du befindest dich in der Deploy-Phase
des Meilensteins Token-Optimierung. Deine Aufgabe ist ausschließlich die Umsetzung des
in Apply genehmigten Designs — keine neuen Architekturentscheidungen.

KONTEXT
Quelle:       token-analyse.md (Analyse-Artefakt, behandelt als Apply-Output)
Inputs:       framework/core/bootstrap.md
              framework/core/deliverables.md
              framework/core/modules.md
              framework/core/phases.md
Ziel:         Unkontrolliertes Token-Wachstum im DAD-M-Framework reduzieren

SCOPE — nur diese Dateien dürfen geändert werden:
  framework/core/bootstrap.md
  framework/core/deliverables.md
  framework/core/modules.md
  framework/core/phases.md

Jede Änderung außerhalb dieses Scopes ist eine Scope-Verletzung und erfordert
explizite Freigabe vor der Ausführung.

IMPLEMENTIERUNGSAUFGABEN — in dieser Reihenfolge ausführen:

1. KRITISCH — Meilenstein-Komprimierung vor Kaskadierung (bootstrap.md, Schritt 6)
   Füge nach Schritt 6 der Prompt-Chain einen expliziten Komprimierungsschritt ein.
   Der Schritt muss beschreiben:
   - Was in einem abgeschlossenen Meilenstein-Output komprimiert wird
     (Decision-Log → Eintrag pro Entscheidung, Findings → nur ungelöste, Artifacts → nur Referenz)
   - Dass das Komprimat den vollständigen Output im Kontext des nächsten Meilensteins ersetzt
   - Format: gleicher Stil wie bestehende Step-Einträge in der Prompt-Chain

2. HOCH — Modulfunde-Caching (modules.md)
   Füge einen Abschnitt "Finding Cache" hinzu. Er muss beschreiben:
   - Dass identische Findings (gleiche finding-id + gleiche artifact-version) nicht erneut
     ausgewertet werden
   - Dass der Cache je Meilenstein gilt und mit Meilensteinabschluss invalidiert wird
   - Wo im Modul-Output der Cache-Status vermerkt wird (cached: true / false)

3. HOCH — Decision-Log-Komprimierung (deliverables.md)
   Erweitere den Abschnitt "Decision log" um eine Komprimierungsregel:
   - Nach Meilensteinabschluss: Einträge werden zu einem Summary-Eintrag pro Kategorie
     zusammengefasst
   - Das Original bleibt als immutable Artefakt erhalten (Referenz im Summary-Eintrag)
   - Format für den Summary-Eintrag als Codeblock, analog zum bestehenden Eintragsformat

4. MITTEL — Modulauswertungen bündeln (modules.md)
   Füge unter dem Modul-Interface-Abschnitt eine Bündelungsregel hinzu:
   - Alle aktiven Module einer Phase werden in einem einzigen Durchlauf aufgerufen
   - Artefakte werden einmal geladen und an alle Module übergeben, nicht pro Modul neu geladen
   - Findings aller Module werden gesammelt, dann gemeinsam gegen die Governance-Matrix geprüft

GUARDRAILS
- Keine neuen Architekturentscheidungen
- Keine Änderungen an Governance-Dateien oder Templates
- Keine Änderungen an Retention-Klassen bestehender Artefakte
- Bei critical-Finding: sofort stoppen, Human-Decision-Trigger auslösen
- Rework-Limit: 2 Versuche pro Finding

PFLICHT-ARTEFAKTE nach Abschluss:
  1. Deploy Output — ausgefüllt nach framework/core/deliverables.md (Additional Deploy output)
  2. Files Changed — exakte Liste der geänderten Dateien und Abschnitte
  3. Acceptance Checklist — jedes AC als binär geprüft (✓ / ✗)
  4. Proofs — für jede Änderung: grep-Beleg, dass der neue Abschnitt vorhanden ist

ACCEPTANCE CRITERIA
  AC-TOKOPT-01: bootstrap.md enthält einen dokumentierten Komprimierungsschritt
                nach Schritt 6 der Prompt-Chain
  AC-TOKOPT-02: modules.md enthält einen Abschnitt "Finding Cache" mit Cache-Invalidierungsregel
  AC-TOKOPT-03: deliverables.md enthält eine Komprimierungsregel im Abschnitt "Decision log"
                inklusive Formatbeispiel
  AC-TOKOPT-04: modules.md enthält eine Bündelungsregel für Modulauswertungen
  AC-TOKOPT-05: Keine der geänderten Dateien verletzt bestehende Guardrails oder
                Retention-Regeln

DEPLOY OUTPUT FORMAT
Schreibe nach Abschluss ein Deploy-Output-Artefakt in folgendem Format:

---
artifact: deploy-output
milestone: token-optimierung
phase: DEPLOY
status: complete | incomplete | blocked
date: <YYYY-MM-DD>
---

## Input Summary
<Verwendete Inputs und Artefakte>

## Implementation Summary
<Was wurde gebaut — kurz, faktisch>

## Files Changed
| Datei | Abschnitt | Art der Änderung |
|-------|-----------|-----------------|
| ...   | ...       | hinzugefügt / geändert |

## Acceptance Checklist
- [ ] AC-TOKOPT-01: ...
- [ ] AC-TOKOPT-02: ...
- [ ] AC-TOKOPT-03: ...
- [ ] AC-TOKOPT-04: ...
- [ ] AC-TOKOPT-05: ...

## Proofs
<Grep-Belege oder Auszüge für jede Änderung>

## Risks and Assumptions
| # | Beschreibung | Severity | Blocking |
|---|---|---|---|
| R1 | <ggf. offene Risiken> | info / low / medium / high / critical | yes / no |

## Next Step
<Was Monitor als erstes prüfen muss>
```

---

## Referenzen

| Artefakt | Pfad | Rolle |
|----------|------|-------|
| Token-Analyse (Apply-Output) | `token-analyse.md` | Implementierungsgrundlage |
| Bootstrap | `framework/core/bootstrap.md` | Änderungsziel #1 |
| Deliverables | `framework/core/deliverables.md` | Änderungsziel #3 |
| Module | `framework/core/modules.md` | Änderungsziele #2 und #4 |
| Phasen | `framework/core/phases.md` | Referenz für Phasenregeln |
| Guardrails | `governance/guardrails.md` | Operative Grenzen |
| Rework-Policy | `governance/rework-and-escalation.md` | Rework-Limit-Regel |
