from pathlib import Path


def _read(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return ""


def build_prompt(project_path: str, phase: str, milestone_id: str, **kwargs) -> str:
    root = Path(project_path)
    setup = root / "context" / "setup"
    decisions = root / "docs" / "decisions"
    framework = root / ".main-framework"

    projectbrief = _read(setup / "projectbrief.md")
    boundaries = _read(setup / "boundaries.md")
    milestone_plan = _read(setup / "milestone-plan.md")
    phases_rules = _read(framework / "framework" / "core" / "phases.md")
    guardrails = _read(framework / "governance" / "guardrails.md")

    context_block = f"""# DAD-M Context

## Projektbrief
{projectbrief}

## Boundaries
{boundaries}

## Milestone Plan
{milestone_plan}

## Phase Rules (Auszug)
{phases_rules}

## Guardrails (Auszug)
{guardrails}
"""

    if phase == "DISCOVER":
        template = _read(framework / "framework" / "templates" / "discover-output.md")
        return f"""{context_block}

---

# Aufgabe: DISCOVER — {milestone_id}

Führe die DISCOVER-Phase für Milestone {milestone_id} durch.

Regeln:
- Nur Fakten und Bestandsaufnahme — keine Lösungsideen, kein Design
- Inventarisiere relevante Dateien, Abhängigkeiten, Risiken und offene Fragen
- Halte dich strikt an die Boundaries

Gib das Ergebnis im folgenden Template-Format aus:

{template}
"""

    if phase == "APPLY":
        discover_out = _read(decisions / f"{milestone_id}-discover-output.md")
        template = _read(framework / "framework" / "templates" / "apply-output.md")
        return f"""{context_block}

## Discover Output ({milestone_id})
{discover_out}

---

# Aufgabe: APPLY — {milestone_id}

Führe die APPLY-Phase für Milestone {milestone_id} durch.

Regeln:
- Nur Design und Architektur — kein Implementierungscode
- Basiere dich ausschließlich auf dem Discover Output
- Definiere Akzeptanzkriterien

Gib das Ergebnis im folgenden Template-Format aus:

{template}
"""

    if phase == "DEPLOY":
        apply_out = _read(decisions / f"{milestone_id}-apply-output.md")
        return f"""{context_block}

## Apply Output ({milestone_id})
{apply_out}

---

# Aufgabe: DEPLOY — {milestone_id}

Implementiere das in APPLY definierte Design.

Regeln:
- Keine neuen Architekturentscheidungen
- Nur innerhalb der deklarierten Scope-Grenzen
- Erstelle alle definierten Deliverables

"""

    if phase == "MONITOR":
        deploy_out = _read(decisions / f"{milestone_id}-deploy-output.md")
        return f"""{context_block}

## Deploy Output ({milestone_id})
{deploy_out}

---

# Aufgabe: MONITOR — {milestone_id}

Validiere das Ergebnis der DEPLOY-Phase.

Regeln:
- Teste alle Akzeptanzkriterien
- Dokumentiere Risiken und Regressions-Risiken
- Keine neuen Features oder stillen Scope-Erweiterungen

"""

    if phase.endswith("_REWORK"):
        base_phase = phase[: -len("_REWORK")]
        rework_attempt = kwargs.get("rework_attempt", 1)
        rework_template = _read(framework / "framework" / "templates" / "rework-plan.md")
        phase_output = _read(decisions / f"{milestone_id}-{base_phase.lower()}-output.md")
        return f"""{context_block}

## Bisheriger {base_phase}-Output
{phase_output}

---

# Aufgabe: Rework — {base_phase} {milestone_id} (Versuch {rework_attempt})

Die Human Decision hat reject oder modify ergeben. Überarbeite den {base_phase}-Output.

Regeln:
- Behalte alles was korrekt ist
- Korrigiere nur was die Entscheidung adressiert
- Kein Scope-Creep

Rework-Template:
{rework_template}
"""

    if phase == "PLAN":
        milestones_rules = _read(framework / "framework" / "core" / "milestones.md")
        return f"""{context_block}

## Milestone Rules
{milestones_rules}

---

# Aufgabe: Milestone-Plan erstellen

Erstelle einen vollständigen Milestone-Plan auf Basis des Projektbriefs und der Boundaries.

Regeln:
- Jeder Milestone enthält: goal, scope, constraints, deliverables, acceptance criteria,
  risks and assumptions, dependencies, priority
- Milestone-IDs folgen dem Schema M1, M2, M3 ...
- Beginne mit M1, enumeriere alle Milestones bis zum Projektabschluss
- Kein Implementierungscode — nur Planung
- Halte dich strikt an die Boundaries

Gib den Plan als Markdown aus. Jeder Milestone beginnt mit einer Überschrift `## M{{n}} — <Titel>`.
"""

    return f"DAD-M Phase {phase} für {milestone_id}\n\nProjektbrief:\n{projectbrief}\n\nBoundaries:\n{boundaries}"
