# Reproducibility

Reproducibility in DAD-M means that another person can review what was done, what it
was based on, and whether the result is supported by real evidence.

This page is reference material for humans. It should not be loaded into the default
AI runtime context unless the task explicitly needs reproducibility guidance.

## Reproducibility requirements

### 1. Documented inputs

Every phase output must record the inputs it used. In DAD-M this is the `Input Summary`
field from [deliverables.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/deliverables.md).

### 2. Traceable decisions

Significant decisions must be written into the milestone decision log. Decisions that
exist only in chat history are not considered reproducible.

### 3. Verifiable proofs

Deploy outputs must contain concrete proofs that the implementation exists and that
acceptance criteria were checked.

Typical proof types:

- test results
- compile checks
- grep or command output
- screenshots
- service status checks

## Practical checklist

Before closing a phase, confirm:

- inputs are recorded
- artifacts are listed
- significant decisions are logged
- proofs are concrete where required
- assumptions are labeled as assumptions

## Related files

- [deliverables.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/deliverables.md)
- [evidence-policy.md](/home/matt/Coding/dadm-framework-main/.main-framework/governance/evidence-policy.md)
- [artifact-retention.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/artifact-retention.md)
- [AI_CONTEXT.md](/home/matt/Coding/dadm-framework-main/.main-framework/AI_CONTEXT.md)
