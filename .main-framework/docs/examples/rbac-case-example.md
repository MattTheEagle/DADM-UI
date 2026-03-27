# RBAC Milestone Example

This page is a compact public example of how DAD-M can structure an RBAC milestone.
It is reference material only and should not be part of the default AI runtime context.

For the archived full example, see
[rbac-case-example.v1.md](/home/matt/Coding/dadm-framework-main/.main-framework/archive/2026-03-26-runtime-optimization-round-4/docs/examples/rbac-case-example.v1.md).

## What the example shows

- milestone definition with goal, scope, constraints, deliverables, risks, and priority
- Discover separating inventory from design
- Apply turning findings into an RBAC design
- Deploy focusing on rollout and safe implementation
- Monitor validating drift, regression risk, and follow-up actions

## Example milestone summary

**Goal**
Design a reusable RBAC authorization model to replace ad-hoc permission checks.

**Key constraints**

- no weaker access control during transition
- consistent permission naming
- no live-environment details in public artifacts

**Core design points**

- deny by default
- role-to-permission mapping instead of hard-coded role checks
- explicit scope handling
- central access evaluation
- audit logging for denied and high-risk actions

**Typical outputs by phase**

- Discover: protected-action inventory, role families, scope model
- Apply: architecture, entities, access-check pattern, test concept
- Deploy: rollout plan, migration safeguards, proof set
- Monitor: regression checks, permission creep review, follow-up list

## Usage note

Use this example for orientation only. Do not load it into ordinary milestone runtime
context unless the task explicitly needs a public example artifact.
