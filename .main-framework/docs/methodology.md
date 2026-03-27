# Methodology

This document explains how DAD-M positions itself as a working method for structured
AI-assisted project execution.

## Design assumption

DAD-M is built on one central design assumption:

AI-assisted project work is easier to review, reproduce, and correct when facts,
design, implementation, and validation are documented separately instead of being
mixed in one long interaction.

This is a design assumption, not an empirical claim.

## What DAD-M is meant to address

DAD-M is intended for work where:

- tasks span more than one step or session
- outputs need later review
- decisions need to remain traceable
- AI participates in analysis, design, or implementation

It addresses recurring failure modes in unstructured AI work:

- facts and assumptions get mixed
- implementation starts before design is stable
- decisions become hard to reconstruct
- outputs are difficult to reproduce

## What DAD-M is not

DAD-M does not:

- replace human judgment
- guarantee AI quality
- prescribe model selection or prompting strategy
- replace domain-specific compliance or governance

## Positioning

DAD-M is a workflow method, not a certification standard and not a general-purpose
project management framework.

Its defining characteristics are:

- milestone-based work
- strict phase separation
- explicit artifacts per phase
- mandatory human-decision triggers in defined cases
- controlled continuity across milestones

## Repository role

This repository documents DAD-M as a public framework artifact. It contains:

- the normative workflow rules
- technical reference material for implementations
- human-oriented onboarding and explanation pages

For runtime loading guidance, use
[AI_CONTEXT.md](/home/matt/Coding/dadm-framework-main/.main-framework/AI_CONTEXT.md).

For implementation contracts and schemas, use
[software-reference.md](/home/matt/Coding/dadm-framework-main/.main-framework/docs/software-reference.md)
only when needed.

## Runtime note

This page is explanatory documentation for humans. It should not be loaded into the
default AI runtime context unless the task explicitly needs methodological framing.
