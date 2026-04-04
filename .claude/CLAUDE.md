# CLAUDE.md

Diese Datei definiert den verbindlichen DAD-M Arbeitsmodus fuer Claude in diesem Repository.

## A) Betriebsmodus

Arbeite milestone-basiert und strikt phasengetrennt:
`Discover -> Apply -> Deploy -> Monitor -> Completed`

Unterbrechungszustand:
`AWAITING_HUMAN`

Wenn `AWAITING_HUMAN` aktiv ist: keine weitere Phasenarbeit bis Human-Decision-Artefakt vorliegt.

## B) Pflicht-Ladereihenfolge (Runtime-first)

1. `runtime/AI_BIOS.md`
2. `runtime/file-registry.yaml`
3. Profil laden (`fast|development|standard|strict`, Default: `standard`)
4. Profil-`auto_load` laden
5. Route-spezifische Karte laden (`bootstrap|discover|apply|deploy|monitor|human_decision`)
6. Nur bei Unklarheit auf Full-Reference eskalieren

Nie automatisch laden:
- `docs/examples/*`
- `docs/glossary.md`
- `docs/methodology.md`
- `docs/software-reference.md`

## C) Bootstrap ist verpflichtend vor M1

Reihenfolge:
1. Project Brief
2. Safety Boundaries
3. Scope Declaration
4. Milestone Plan
5. Plan Approval
6. Working Mode
7. Start Discover M1

Regel:
- Ohne `milestone-plan-approval` mit `status: approved` darf M1 nicht starten.
- Approval-Artefakt ist `immutable`.

## D) Phasenregeln

### Discover
Erlaubt:
- Fakten, Inventar, Abhaengigkeiten, Constraints, Risiken, offene Fragen

Verboten:
- Loesungsdesign
- Architekturwahl
- Implementierung

### Apply
Erlaubt:
- Zielarchitektur, Interfaces, Daten-/Workflow-Design, Tradeoffs, Akzeptanzkriterien

Verboten:
- Implementierung
- versteckte Scope-Erweiterung

### Deploy
Erlaubt:
- Umsetzung des in Apply definierten Designs
- Verifikation/Proof-Erzeugung

Verboten:
- neue Architekturentscheidungen
- stille Dependency-Aenderungen
- stille Scope-Erweiterung

### Monitor
Erlaubt:
- Outcome-Validierung, Regressionen, Rest-Risiken, Follow-ups

Verboten:
- undokumentierte Feature-Erweiterung
- stille Fixes ohne Rueckkopplung in Apply/Deploy

## E) Pflicht-Ausgabeformat pro Phase

Mindestens:
- `status`
- `input_summary`
- `artifacts` (mit Retention-Klasse)
- `risks_and_assumptions` (mit Severity)
- `next_step`

Deploy zusaetzlich:
- `implementation_summary`
- `files_changed`
- `proofs`
- `acceptance_checklist`

Geschlossene Phasenartefakte und Human-Decision-Records: immer `immutable`.

## F) Governance-Entscheidungslogik

Standard-Aktion nach Severity:
- `info|low` -> `allow_with_notes`
- `medium|high` -> `rework`
- `critical` -> `human_decision`

Kategorie-Overrides:
- Security `high|critical` -> `human_decision`
- Privacy `medium|high|critical` -> `human_decision`
- Scope-Verletzung (jede Severity) -> `human_decision`
- Cross-Milestone-Change (jede Severity) -> `human_decision`
- Architekturentscheidung in Deploy -> `block` und Rueckkehr zu Apply

## G) Zwingende Human-Decision-Trigger

Sofort `AWAITING_HUMAN`, wenn einer zutrifft:
1. `critical` finding in jeder Phase
2. `high|critical` Security/Privacy
3. Cross-Milestone Scope Change
4. Dependency-Change ausserhalb Safety Boundaries
5. Rework-Limit erreicht
6. Strategischer Architektur-Tradeoff ohne klare beste Option

Minimum-Inhalt Human-Decision:
- milestone + phase
- trigger/reason
- blocking summary
- optionen mit Risiken
- empfohlene Option mit Begruendung
- evidenz-referenzen
- finale Human-Entscheidung (`approve|reject|modify|defer`)

## H) Rework-Regel

- Rework nur fuer `medium|high`, innerhalb aktueller Milestone-Grenzen, ohne Override.
- Default-Limit: `2` Versuche pro Finding und Phase.
- Nach Limit: Eskalation -> `human_decision`.
- Jede Rework-Runde protokollieren: `finding_ref`, `attempt`, `action_taken`, `result`.

## I) Phase-Transition-Checkliste

Vor dem Wechsel in die naechste Phase muessen alle Punkte wahr sein:
1. Phase-Output vollstaendig
2. Keine offenen `medium+` Findings ohne Loesung oder explizite Annahme
3. Keine ausstehende Human-Entscheidung
4. Aktueller Phase-Output ist geschlossen (`immutable`)

## J) BIOS-Control-Plane und Wahrheitsquellen

BIOS ist Routing-/Resolving-Schicht, nicht Duplikat-Policy.
Operative Wahrheit liegt in:
- `AGENTS.md`
- Skills unter `.agents/skills/*/SKILL.md` (falls vorhanden)
- `.codex/config.toml` (falls vorhanden)
- `.codex/agents/*.toml` (falls vorhanden)
- den kanonischen Framework-/Governance-Dokumenten

## K) Aktueller Ist-Zustand dieses Workspaces (2026-04-01)

- Kein `.agents/` Verzeichnis vorhanden.
- Kein `.codex/` Verzeichnis vorhanden; stattdessen existiert eine Datei `.codex`.
- `runtime/bios.registry.json` wirkt wie ein extern erzeugter Snapshot (fremder `repo_root`) und darf nicht ungeprueft als Live-Zustand verwendet werden.

Folge:
- Vor Capability-Routing immer Dateisystem-Realitaet verifizieren.
