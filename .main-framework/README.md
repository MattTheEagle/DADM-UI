# DAD-M Framework

DAD-M is a structured workflow for AI-assisted project work. It separates analysis,
design, implementation, and validation into four explicit phases: Discover, Apply,
Deploy, and Monitor.

This README is for human onboarding. It is not the preferred runtime context for AI
execution. For AI loading guidance, use `AI_CONTEXT.md`.

## Start here

1. Read `docs/overview.md` for the high-level method summary.
2. Use `framework/core/bootstrap.md` for the setup sequence.
3. Use `framework/prompts/bootstrap-prompts.md` only when you need prompt wording.
4. Run milestone work with the core runtime files listed in `AI_CONTEXT.md`.

## Runtime boundary

The standard runtime context should stay small. Do not load the full repository by
default. In particular, keep these areas out of ordinary execution context unless a
task explicitly asks for them:

- `docs/decisions/`
- `docs/examples/`
- `docs/variants/`
- `archive/`

## Repository structure

- `AI_CONTEXT.md` — AI load guide and runtime boundary
- `framework/core/` — normative workflow rules
- `framework/prompts/` — prompt wording used to run setup flows
- `framework/templates/` — reusable output templates
- `governance/` — rules, severity, evidence, and policy links
- `docs/` — human-facing explanations, examples, and reference material
- `archive/` — versioned copies of replaced documents

## Core runtime files

- `framework/core/phases.md`
- `framework/core/milestones.md`
- `framework/core/deliverables.md`
- `governance/guardrails.md`

Add these only when needed:

- `framework/core/bootstrap.md`
- `framework/prompts/bootstrap-prompts.md`
- `framework/core/modules.md`
- `docs/software-reference.md`
- `docs/glossary.md`

## Technical reference

`docs/software-reference.md` is the machine-oriented contract reference for software
implementations. It should be loaded selectively, not by default.
