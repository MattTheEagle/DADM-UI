# Software Reference

This document is the technical contract reference for software implementations of
DAD-M. It is not part of the default runtime context; load it only when a task needs
schemas, parser targets, state-machine rules, or policy vocabulary.

For runtime loading guidance, see `AI_CONTEXT.md`.

## What this file is for

Use this file when an implementation needs to encode or validate:

- milestone phase states
- transition gates
- module I/O contracts
- severity action mapping
- human decision record fields
- scope enforcement rules
- artifact retention rules

## Phase state machine

```text
CREATED -> DISCOVER -> APPLY -> DEPLOY -> MONITOR -> COMPLETED
                                            -> AWAITING_HUMAN
```

Rules:

1. States progress in order.
2. `AWAITING_HUMAN` is reachable from any active phase when a mandatory trigger fires.
3. A phase may advance only if output is complete, no blocking finding remains open,
   and no human decision is pending.

## Human decision triggers

An implementation must enter `AWAITING_HUMAN` when any of these conditions holds:

- any `critical` finding
- any `security` or `privacy` finding at `high` or `critical`
- any approved-scope extension across milestone boundaries
- any dependency change outside approved safety boundaries
- rework limit reached without resolution
- a finding in category `strategic_architecture_tradeoff`

Operative form: `governance/policies/human-decision-policy.yaml`

## Module contract

### Input

```json
{
  "phase": "DISCOVER | APPLY | DEPLOY | MONITOR",
  "artifacts": [
    {
      "id": "<artifact identifier>",
      "version": "<version string or content hash>"
    }
  ]
}
```

### Output

```json
{
  "module_name": "<string>",
  "module_version": "<semver>",
  "phase": "<phase>",
  "findings": [
    {
      "id": "<unique within this result>",
      "severity": "info | low | medium | high | critical",
      "category": "<string>",
      "location": "<optional>",
      "message": "<human-readable description>",
      "cached": "true | false"
    }
  ]
}
```

If there are no findings, return `"findings": []`.

## Severity action mapping

```text
info or low  -> allow_with_notes
medium       -> rework
high         -> rework
critical     -> human_decision
```

Additional rules:

- category overrides come from `governance/policies/severity-policy.yaml`
- rework escalation comes from `governance/policies/rework-policy.yaml`
- `architecture_decision_in_deploy` blocks Deploy and returns work to Apply

## Phase output minimum schema

```json
{
  "phase": "DISCOVER | APPLY | DEPLOY | MONITOR",
  "milestone_id": "<string>",
  "status": "in_progress | complete | blocked | awaiting_human_decision",
  "input_summary": "<string>",
  "artifacts": [
    {
      "name": "<string>",
      "retention": "immutable | versioned | mutable"
    }
  ],
  "risks_and_assumptions": [
    {
      "severity": "info | low | medium | high | critical",
      "description": "<string>"
    }
  ],
  "next_step": "<string>"
}
```

Deploy additionally records `implementation_summary`, `files_changed`, `proofs`, and
`acceptance_checklist`.

## Human decision record minimum schema

```json
{
  "artifact": "human-decision-record",
  "milestone": "<string>",
  "phase": "<phase>",
  "trigger": "<HDT-01 to HDT-06>",
  "date": "<YYYY-MM-DD>",
  "decided_by": "<name or role>",
  "summary": "<string>",
  "blocking_reasons": ["<string>"],
  "options": [
    {
      "option": "<string>",
      "risks": "<string>"
    }
  ],
  "recommended_option": "<string>",
  "evidence_refs": ["<string>"],
  "decision": "approve | reject | modify | defer",
  "decision_notes": "<string>"
}
```

Retention class: `immutable`

## Scope and retention enforcement

- any write outside the approved scope is a scope violation
- scope extensions require human approval before they become active
- `immutable` artifacts cannot be changed after closing
- `versioned` artifacts change only through new versions
- `mutable` artifacts may change while active

## Related files

- `framework/core/phases.md`
- `framework/core/deliverables.md`
- `framework/core/modules.md`
- `governance/guardrails.md`
- `governance/policies/`
