# Overview

DAD-M is a milestone-based workflow for AI-assisted project work. It separates work
into four phases:

1. Discover
2. Apply
3. Deploy
4. Monitor

Each milestone moves through the same cycle. Monitor closes the milestone and feeds
the next one through a compressed summary rather than full prior phase outputs.

## Core idea

DAD-M is built on a simple design assumption: reviewability improves when facts,
design, implementation, and validation are documented separately instead of being
mixed in one long interaction.

The method turns project work into explicit artifacts with scope, decisions, proofs,
and handoff points.

## What DAD-M adds

- phase boundaries instead of mixed work
- milestone planning instead of one large request
- explicit approval before execution begins
- human-decision pauses for high-risk situations
- artifact-based continuity across longer projects

## Before milestone work starts

Bootstrap creates the initial project structure:

1. project brief
2. safety boundaries
3. scope declaration
4. milestone plan
5. plan approval
6. working mode

Use [bootstrap.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/bootstrap.md)
for setup rules and
[bootstrap-prompts.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/prompts/bootstrap-prompts.md)
only when you need prompt wording for the setup conversation.

## Runtime note

This page is for human orientation. For AI runtime loading guidance, use
[AI_CONTEXT.md](/home/matt/Coding/dadm-framework-main/.main-framework/AI_CONTEXT.md).

## Related pages

- [getting-started.md](/home/matt/Coding/dadm-framework-main/.main-framework/docs/getting-started.md)
- [use-cases.md](/home/matt/Coding/dadm-framework-main/.main-framework/docs/use-cases.md)
- [phases.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/phases.md)
- [guardrails.md](/home/matt/Coding/dadm-framework-main/.main-framework/governance/guardrails.md)
