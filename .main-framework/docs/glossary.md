# Glossary

This glossary keeps only the core terms needed for normal framework reading. It is a
lookup reference for humans and should not be part of the default AI runtime context.

For runtime loading guidance, use
[AI_CONTEXT.md](/home/matt/Coding/dadm-framework-main/.main-framework/AI_CONTEXT.md).

## Core terms

**Artifact**
Documented output produced during milestone work. Artifacts have a retention class.

**AWAITING_HUMAN**
Pause state entered when a mandatory human-decision trigger fires.

**Bootstrap**
One-time setup before milestone work: project brief, safety boundaries, scope,
milestone plan, approval, working mode.

**Decision Log**
Append-only record of significant decisions made during a milestone.

**Deliverable**
Structured phase output. In milestone planning, "deliverables" can also mean planned
outputs for the milestone.

**Finding**
Structured observation from a check or module, including severity and category.

**Human Decision Record**
Immutable artifact documenting a human decision taken after a mandatory trigger.

**Milestone**
Basic unit of work that runs through Discover, Apply, Deploy, and Monitor.

**Module**
Self-contained check unit that evaluates artifacts and emits findings.

**Phase**
One of the four DAD-M work stages: Discover, Apply, Deploy, Monitor.

**Proof**
Concrete evidence that work was carried out or validated.

**Retention Class**
Mutability category of an artifact: `immutable`, `versioned`, or `mutable`.

**Rework**
Intra-phase correction loop for medium or high findings until resolved or escalated.

**Scope**
Approved boundary of what the project or milestone may touch.

## Related files

- [phases.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/phases.md)
- [deliverables.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/deliverables.md)
- [guardrails.md](/home/matt/Coding/dadm-framework-main/.main-framework/governance/guardrails.md)
- [modules.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/modules.md)
