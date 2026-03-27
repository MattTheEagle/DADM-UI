# AI_CONTEXT — DAD-M Runtime Load Guide

This file is the AI entry point for `.main-framework`.

Load only what is needed for the current task. DAD-M is a milestone-based workflow
that separates work into four phases:

- `DISCOVER` — facts only
- `APPLY` — design only
- `DEPLOY` — implementation only
- `MONITOR` — validation only

## Default runtime set

Use this minimal set for normal milestone work:

| Need | File |
| --- | --- |
| phase rules | `framework/core/phases.md` |
| milestone fields | `framework/core/milestones.md` |
| output structure | `framework/core/deliverables.md` |
| human-decision and scope guardrails | `governance/guardrails.md` |

Load these only when required:

| When needed | File |
| --- | --- |
| project setup or milestone bootstrapping | `framework/core/bootstrap.md` |
| bootstrap prompt wording | `framework/prompts/bootstrap-prompts.md` |
| automated checks or profiles | `framework/core/modules.md` |
| machine-readable contracts and schemas | `docs/software-reference.md` |
| term lookup only | `docs/glossary.md` |

## Do not load by default

These files are reference or archive material and should stay out of the standard
context unless the task explicitly asks for them:

- `docs/decisions/`
- `docs/examples/`
- `docs/methodology.md`
- `docs/reproducibility.md`
- `docs/use-cases.md`
- `docs/variants/`
- `archive/`

## Runtime rules

1. Prefer the default runtime set over broad repository loading.
2. Do not load `docs/decisions/` for ordinary execution; use it only for audits,
   historical traceability, or change review.
3. If a milestone is already closed, load its compressed summary artifact rather than
   all full phase outputs.
4. Use `docs/software-reference.md` only when an implementation needs schemas,
   state-machine rules, or policy vocabulary.
5. Use `README.md` for human onboarding, not as runtime context.

## Escalation map

- Setup task: add `framework/core/bootstrap.md`
- Prompt authoring task: add `framework/prompts/bootstrap-prompts.md`
- Compliance or automation task: add `framework/core/modules.md`
- Contract or parser implementation task: add `docs/software-reference.md`
- Terminology dispute: add `docs/glossary.md`

## Source of truth

The authoritative content still lives in the referenced core, governance, and policy
files. This document exists to keep runtime context small and predictable.
