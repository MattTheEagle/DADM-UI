from pathlib import Path

# Maps profile -> auto_load card paths (relative to framework root)
_PROFILE_CARDS: dict[str, list[str]] = {
    "fast": [
        "runtime/cards/core-rules.md",
        "runtime/cards/phase-map.md",
        "runtime/cards/deliverables-min.md",
    ],
    "development": [
        "runtime/cards/core-rules.md",
        "runtime/cards/phase-map.md",
        "runtime/cards/deliverables-min.md",
        "runtime/cards/governance-min.md",
    ],
    "standard": [
        "runtime/cards/core-rules.md",
        "runtime/cards/phase-map.md",
        "runtime/cards/deliverables-min.md",
        "runtime/cards/governance-min.md",
    ],
    "strict": [
        "runtime/cards/core-rules.md",
        "runtime/cards/phase-map.md",
        "runtime/cards/deliverables-min.md",
        "runtime/cards/governance-min.md",
        "runtime/cards/human-decision-card.md",
        "governance/governance-matrix.md",
        "governance/rework-and-escalation.md",
    ],
}

# Maps phase -> route card path
_ROUTE_CARDS: dict[str, list[str]] = {
    "DISCOVER":        ["runtime/cards/discover-card.md", "runtime/cards/deliverables-min.md"],
    "APPLY":           ["runtime/cards/apply-card.md",    "runtime/cards/deliverables-min.md"],
    "DEPLOY":          ["runtime/cards/deploy-card.md",   "runtime/cards/deliverables-min.md"],
    "MONITOR":         ["runtime/cards/monitor-card.md",  "runtime/cards/deliverables-min.md"],
    "PLAN":            ["runtime/cards/bootstrap-card.md"],
    "HUMAN_DECISION":  ["runtime/cards/human-decision-card.md", "governance/governance-matrix.md"],
}


def _read(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return ""


def _load_cards(framework: Path, paths: list[str]) -> str:
    """Load and concatenate a list of card paths, deduplicating."""
    seen: set[str] = set()
    blocks: list[str] = []
    for rel in paths:
        if rel in seen:
            continue
        seen.add(rel)
        content = _read(framework / rel)
        if content:
            blocks.append(content)
    return "\n\n".join(blocks)


def _build_runtime_context(framework: Path, phase: str, profile: str = "standard") -> str:
    """Build the AI_BIOS runtime context block for the given phase."""
    profile_paths = _PROFILE_CARDS.get(profile, _PROFILE_CARDS["standard"])
    route_paths = _ROUTE_CARDS.get(phase, [])

    # Deduplicate: route cards may overlap with profile cards
    all_paths = list(dict.fromkeys(profile_paths + route_paths))
    return _load_cards(framework, all_paths)


def _build_trigger_block(trigger: dict | None) -> str:
    if not trigger:
        return ""
    name = str(trigger.get("name", "UNKNOWN"))
    lines = [f"- name: {name}"]
    for key, value in trigger.items():
        if key == "name":
            continue
        lines.append(f"- {key}: {value}")
    return "# Workflow Trigger\n\n" + "\n".join(lines) + "\n"


def _human_decision_marker_contract() -> str:
    return (
        "Wenn eine Human Decision erforderlich ist, gib exakt folgende Marker-Ausgabe aus:\n"
        "EVENT:HUMAN_DECISION_REQUIRED\n"
        "Optional in der naechsten Zeile:\n"
        "EVENT_DATA: {\"reason\":\"...\",\"options\":[\"...\"],\"recommended\":\"...\"}\n"
        "Nutze den Marker nur dann, wenn wirklich eine menschliche Entscheidung benoetigt wird."
    )


def build_prompt(project_path: str, phase: str, milestone_id: str,
                 profile: str = "standard", **kwargs) -> str:
    root = Path(project_path)
    setup = root / "context" / "setup"
    decisions = root / "docs" / "decisions"
    framework = root / ".dadm-main-framework"
    trigger = kwargs.get("trigger")
    trigger_block = _build_trigger_block(trigger)

    if phase == "SETUP":
        user_input = kwargs.get("user_input", "")
        input_mode = kwargs.get("input_mode", "Fortgeschritten")
        coder = kwargs.get("coder", "Claude")
        bios = _read(root / ".dadm-main-framework" / "runtime" / "AI_BIOS.md")
        bootstrap_card = _read(root / ".dadm-main-framework" / "runtime" / "cards" / "bootstrap-card.md")
        if coder == "Codex":
            coder_context_path = root / ".codex" / "AGENTS.md"
            coder_context_fallback = root / ".codex" / "codex.md"
            coder_context = _read(coder_context_path) or _read(coder_context_fallback)
            coder_context_title = ".codex/AGENTS.md"
        else:
            coder_context = _read(root / ".claude" / "CLAUDE.md")
            coder_context_title = ".claude/CLAUDE.md"
        coder_context_block = ""
        if coder_context:
            coder_context_block = (
                "\n\n---\n\n"
                f"Kontext aus `{coder_context_title}` ({coder}):\n\n"
                f"{coder_context}"
            )
        if input_mode == "Fortgeschritten":
            return (
                f"{bios}\n\n---\n\n{bootstrap_card}\n\n---\n\n"
                f"Profil: {profile}\n\n"
                f"Coder: {coder}\n\n"
                f"{trigger_block}\n"
                f"Du befindest dich in Bootstrap — Setup Phase 1+2 (Projektbrief und Safety Boundaries).\n"
                f"Der Nutzer hat bereits alle Angaben vorbereitet. Lies sie, stelle Rückfragen wenn etwas unklar ist, "
                f"und fasse danach das Ergebnis in folgendem Format zusammen:\n\n"
                f"## Projektbrief\n"
                f"<Projektname, Ziel, Messbarer Endzustand, Technologien, Zeitrahmen, Nicht-Ziele>\n\n"
                f"## Boundaries\n"
                f"<Erlaubte Bereiche, verbotene Bereiche, Dependency-Änderungen, Netzwerkzugriff, Pflichtbeweise, Milestone-Größe>\n\n"
                f"Erstelle KEINEN Milestone-Plan — nur Projektbrief und Boundaries.\n\n"
                f"Nutzereingabe:\n{user_input}"
                f"{coder_context_block}"
            )
        else:
            return (
                f"{bios}\n\n---\n\n{bootstrap_card}\n\n---\n\n"
                f"Profil: {profile}\n\n"
                f"Coder: {coder}\n\n"
                f"{trigger_block}\n"
                f"Du befindest dich in Bootstrap — Setup Phase 1 (Projektbrief).\n"
                f"Stelle dem Nutzer folgende Fragen, nummeriert und klar formatiert:\n\n"
                f"1. Projektname\n"
                f"2. Ziel — in einem Satz\n"
                f"3. Messbarer Endzustand — woran erkennst du, dass es fertig ist?\n"
                f"4. Technologien oder Umgebung\n"
                f"5. Zeitrahmen — falls relevant, sonst \"nicht relevant\"\n"
                f"6. Nicht-Ziele — was ist explizit außerhalb des Scope?\n\n"
                f"Gib nur die Fragen aus, keine zusätzliche Erklärung.\n\n"
                f"Erste Nutzereingabe:\n{user_input}"
                f"{coder_context_block}"
            )

    projectbrief   = _read(setup / "projectbrief.md")
    boundaries     = _read(setup / "boundaries.md")
    milestone_plan = _read(setup / "milestone-plan.md")

    # AI_BIOS load order: profile cards + route cards
    runtime_context = _build_runtime_context(framework, phase, profile)

    project_block = f"""# Project Context

## Projektbrief
{projectbrief}

## Boundaries
{boundaries}

## Milestone Plan
{milestone_plan}
"""

    runtime_block = f"""# DAD-M Runtime Context ({profile} profile)

{runtime_context}
"""

    if phase == "DISCOVER":
        template = _read(framework / "framework" / "templates" / "discover-output.md")
        hd_marker_contract = _human_decision_marker_contract()
        return f"""{runtime_block}
---

{trigger_block}

---

{project_block}
---

# Aufgabe: DISCOVER — {milestone_id}

Führe die DISCOVER-Phase für Milestone {milestone_id} durch.

Regeln:
- Nur Fakten und Bestandsaufnahme — keine Lösungsideen, kein Design
- Inventarisiere relevante Dateien, Abhängigkeiten, Risiken und offene Fragen
- Halte dich strikt an die Boundaries
 - {hd_marker_contract}

Gib das Ergebnis im folgenden Template-Format aus:

{template}
"""

    if phase == "APPLY":
        discover_out = _read(decisions / f"{milestone_id}-discover-output.md")
        template = _read(framework / "framework" / "templates" / "apply-output.md")
        hd_marker_contract = _human_decision_marker_contract()
        return f"""{runtime_block}
---

{trigger_block}

---

{project_block}
## Discover Output ({milestone_id})
{discover_out}

---

# Aufgabe: APPLY — {milestone_id}

Führe die APPLY-Phase für Milestone {milestone_id} durch.

Regeln:
- Nur Design und Architektur — kein Implementierungscode
- Basiere dich ausschließlich auf dem Discover Output
- Definiere Akzeptanzkriterien
 - {hd_marker_contract}

Gib das Ergebnis im folgenden Template-Format aus:

{template}
"""

    if phase == "DEPLOY":
        apply_out = _read(decisions / f"{milestone_id}-apply-output.md")
        hd_marker_contract = _human_decision_marker_contract()
        return f"""{runtime_block}
---

{trigger_block}

---

{project_block}
## Apply Output ({milestone_id})
{apply_out}

---

# Aufgabe: DEPLOY — {milestone_id}

Implementiere das in APPLY definierte Design.

Regeln:
- Keine neuen Architekturentscheidungen
- Nur innerhalb der deklarierten Scope-Grenzen
- Erstelle alle definierten Deliverables
 - {hd_marker_contract}

"""

    if phase == "MONITOR":
        deploy_out = _read(decisions / f"{milestone_id}-deploy-output.md")
        hd_marker_contract = _human_decision_marker_contract()
        return f"""{runtime_block}
---

{trigger_block}

---

{project_block}
## Deploy Output ({milestone_id})
{deploy_out}

---

# Aufgabe: MONITOR — {milestone_id}

Validiere das Ergebnis der DEPLOY-Phase.

Regeln:
- Teste alle Akzeptanzkriterien
- Dokumentiere Risiken und Regressions-Risiken
- Keine neuen Features oder stillen Scope-Erweiterungen
 - {hd_marker_contract}

"""

    if phase.endswith("_REWORK"):
        base_phase = phase[: -len("_REWORK")]
        rework_attempt = kwargs.get("rework_attempt", 1)
        rework_template = _read(framework / "framework" / "templates" / "rework-plan.md")
        phase_output = _read(decisions / f"{milestone_id}-{base_phase.lower()}-output.md")
        hd_marker_contract = _human_decision_marker_contract()
        return f"""{runtime_block}
---

{trigger_block}

---

{project_block}
## Bisheriger {base_phase}-Output
{phase_output}

---

# Aufgabe: Rework — {base_phase} {milestone_id} (Versuch {rework_attempt})

Die Human Decision hat reject oder modify ergeben. Überarbeite den {base_phase}-Output.

Regeln:
- Behalte alles was korrekt ist
- Korrigiere nur was die Entscheidung adressiert
- Kein Scope-Creep
 - {hd_marker_contract}

Rework-Template:
{rework_template}
"""

    if phase == "PLAN":
        milestones_rules = _read(framework / "framework" / "core" / "milestones.md")
        return f"""{runtime_block}
---

{trigger_block}

---

{project_block}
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

    return f"DAD-M Phase {phase} für {milestone_id}\n\n{project_block}"
