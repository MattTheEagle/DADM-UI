# Bootstrap

Bootstrap is the one-time project setup that happens before milestone execution.
This file defines the required setup sequence and artifacts. Prompt wording lives in
`framework/prompts/bootstrap-prompts.md`.

## Setup sequence

1. Create the project brief.
2. Define the safety boundaries.
3. Declare the project scope.
4. Build the milestone plan.
5. Obtain approval for the milestone plan.
6. Decide whether planning and implementation happen in one chat or separate chats.
7. Start Discover for milestone `M1`.

## Required setup inputs

### Project brief

- project name
- goal in one sentence
- measurable end state
- technologies or environment
- timeframe if relevant
- non-goals
- specific ideas

### Safety boundaries

- which areas may be changed
- which areas are off limits
- whether dependency changes are allowed
- whether network access is allowed
- which proofs are mandatory
- preferred milestone size

### Scope declaration

List the specific files, folders, systems, or domains this project is allowed to touch.
Anything not listed is off limits by default. Any write outside the declaration is a
scope violation and must be approved explicitly before proceeding.

Format: one item per line, as specific as possible.

### Milestone plan

For each milestone define:

- goal
- scope
- deliverables
- acceptance criteria
- risks with severity
- dependencies
- priority

## Approval checkpoint

After the milestone plan is written, obtain explicit approval before starting `M1`.
Record the approval as a separate artifact:

```text
artifact: milestone-plan-approval
plan-version: <version>
status: approved | rejected | deferred
date: <YYYY-MM-DD>
decided-by: <name or role>
notes: <optional>
```

This is the first immutable artifact of the project. If the plan changes significantly,
create a new version and obtain a new approval. The old approval remains on record.

Operative form: `governance/policies/approval-policy.yaml`

## Milestone handoff

Once setup is complete, the workflow continues in this order:

1. Generate Discover input for `M1`
2. Run Discover
3. Generate Apply input
4. Run Apply
5. Continue later with Deploy and Monitor under the normal phase rules

Keep phase boundaries intact. If a `critical` finding appears, stop and trigger a
human decision before continuing.

## Milestone transition

After a milestone completes Discover, Apply, Deploy, and Monitor, create a milestone
summary before starting the next Discover. The summary replaces the full phase outputs
in the next milestone's runtime context.

The milestone summary contains:

- decision log summary
- unresolved findings only
- artifact references only

The full phase outputs remain on record as immutable artifacts.
