# AGENTS.md

Diese Datei ist die operative Kurzspezifikation fuer Agentenarbeit in diesem Repository.
Sie beschreibt den DAD-M Workflow vollstaendig und verweist fuer kanonische Details auf die Quell-Dokumente.

## 1) Ziel und Prinzip

DAD-M trennt strikt:
- `Discover` (Fakten)
- `Apply` (Design)
- `Deploy` (Implementierung)
- `Monitor` (Validierung)

Nie Phasen mischen. Jede Phase erzeugt strukturierte, nachvollziehbare Artefakte.

Kanonische Quellen:
- `framework/core/phases.md`
- `framework/core/bootstrap.md`
- `framework/core/deliverables.md`
- `governance/guardrails.md`
- `governance/governance-matrix.md`

## 2) Runtime-Start (Pflichtreihenfolge)

1. `runtime/AI_BIOS.md` lesen.
2. `runtime/file-registry.yaml` lesen.
3. Profil waehlen: `fast` | `development` | `standard` | `strict`.
4. Profil-`auto_load` laden.
5. Route laden je Aktivitaet:
   - `bootstrap`
   - `discover`
   - `apply`
   - `deploy`
   - `monitor`
   - `human_decision`
6. Nur bei Bedarf auf Referenzdokumente eskalieren.

Default-Profil ohne explizite Vorgabe: `standard`.

Nie auto-laden:
- `docs/examples/*`
- `docs/glossary.md`
- `docs/methodology.md`
- `docs/software-reference.md`

## 3) Bootstrap vor M1 (verbindlich)

Reihenfolge:
1. Project Brief
2. Safety Boundaries
3. Scope Declaration
4. Milestone Plan
5. Plan Approval (immutable Artefakt)
6. Working Mode
7. Discover fuer `M1`

Ohne genehmigtes Artefakt `milestone-plan-approval` darf `M1` nicht starten.

Pflichtfelder Approval-Artefakt:
- `plan_version`
- `status` (`approved|rejected|deferred`)
- `date` (`YYYY-MM-DD`)
- `decided_by`

Quelle: `governance/policies/approval-policy.yaml`.

## 4) Phasenvertrag (Allowed / Forbidden)

### Discover
Allowed:
- Inventar, Ist-Zustand, Abhaengigkeiten, Risiken, offene Fragen

Forbidden:
- Loesungsdesign
- Architekturentscheidungen
- Implementierung

### Apply
Allowed:
- Architektur-/Interface-Design
- Datenmodell/Workflow
- Tradeoff-Analyse
- Akzeptanzkriterien schaerfen

Forbidden:
- Implementierung
- Verdeckte Scope-Erweiterung

### Deploy
Allowed:
- Umsetzung des freigegebenen Apply-Designs
- Tests/Checks/Proofs

Forbidden:
- Neue Architekturentscheidungen
- Stille Dependency-Aenderungen
- Stille Scope-Erweiterung

### Monitor
Allowed:
- Validieren, Regressionen, Rest-Risiken, Folgeempfehlungen

Forbidden:
- Undokumentierte Feature-Erweiterung
- Stille Korrekturen, die eigentlich Apply/Deploy neu oeffnen

## 5) Pflicht-Output je Phase

Jede Phase muss enthalten:
- `status`
- `input_summary`
- `artifacts` inkl. Retention-Klasse
- `risks_and_assumptions` inkl. Severity
- `next_step`

Deploy zusaetzlich:
- `implementation_summary`
- `files_changed`
- `proofs`
- `acceptance_checklist`

Geschlossene Phase-Outputs und Human-Decision-Records sind `immutable`.

## 6) Governance, Severity, Human Gates

Severity-Level:
- `info`, `low` -> `allow_with_notes`
- `medium`, `high` -> `rework`
- `critical` -> `human_decision`

Kategorie-Overrides (Auszug):
- Security: `high|critical` -> `human_decision`
- Privacy: `medium|high|critical` -> `human_decision`
- Scope-Verletzung: jede Severity -> `human_decision`
- Cross-Milestone-Change: jede Severity -> `human_decision`
- Architekturentscheidung in Deploy: `block` (zurueck nach Apply)

Mandatory Human Decision Trigger (6):
1. `critical` Finding
2. `high|critical` Security/Privacy
3. Cross-Milestone Scope Change
4. Dependency-Change ausserhalb Safety Boundaries
5. Rework-Limit erreicht
6. Strategischer Architektur-Tradeoff ohne klare beste Option

Wenn Trigger feuert: Zustand `AWAITING_HUMAN`, keine Phasenfortsetzung bis Entscheidungsartefakt.

## 7) Rework-Regel

- Rework nur fuer `medium|high`, innerhalb aktueller Milestone-Scopes, ohne Override.
- Standardlimit: `2` Versuche pro Finding und Phase.
- Nach 2 erfolglosen Versuchen: Eskalation -> `human_decision`.
- Jede Rework-Schleife dokumentieren (`finding_ref`, `attempt`, `action_taken`, `result`).

Quelle: `governance/rework-and-escalation.md` und `governance/policies/rework-policy.yaml`.

## 8) Phasenuebergang (Gate-Check)

Vor naechster Phase muss gelten:
1. Aktueller Phase-Output vollstaendig
2. Keine offenen `medium+` Findings ohne Loesung/akzeptierte Entscheidung
3. Kein offener Human-Decision-Punkt
4. Phase als geschlossen markiert (`immutable`)

## 9) BIOS-Control-Plane-Regeln

BIOS ist Resolver/Router, nicht zweite Source of Truth.
Operative Quellen bleiben:
- `AGENTS.md` (diese Datei)
- Skills (`.agents/skills/*/SKILL.md`) falls vorhanden
- Codex-Config (`.codex/config.toml`) falls vorhanden
- Agent-Definitionen (`.codex/agents/*.toml`) falls vorhanden
- capability-spezifische Dokumentation

## 10) Aktueller Repo-Status (wichtig fuer fehlerfreie Ausfuehrung)

Zum Stand 2026-04-01 in diesem Workspace:
- Es gibt **kein** `.agents/` Verzeichnis.
- Es gibt **kein** `.codex/` Verzeichnis; stattdessen existiert eine Datei `.codex`.
- `runtime/bios.registry.json` enthaelt Eintraege aus einem anderen Repo-Pfad und ist als Snapshot zu behandeln, nicht als garantierter Ist-Zustand dieses Workspaces.

Daher: Capability-Routing immer gegen tatsaechlich vorhandene Dateien verifizieren, nicht blind aus der Registry uebernehmen.
