# Getting Started

This is the shortest human-facing path to a new DAD-M project.

## 1. Set up the project

Capture:

- project brief
- safety boundaries
- scope declaration
- milestone plan
- explicit plan approval

Use [bootstrap.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/bootstrap.md)
for the required setup structure.

Use [bootstrap-prompts.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/prompts/bootstrap-prompts.md)
only if you want ready-made prompt wording for the setup chat.

## 2. Start milestone M1

Run the first milestone through the four phases in order:

1. Discover
2. Apply
3. Deploy
4. Monitor

Use [deliverables.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/deliverables.md)
for the required output structure.

## 3. Continue milestone by milestone

After Monitor, carry forward only the compressed milestone summary plus unresolved
findings and artifact references. Do not reload all prior full phase outputs into the
next milestone by default.

## 4. Keep runtime context small

For AI execution, prefer the runtime guidance in
[AI_CONTEXT.md](/home/matt/Coding/dadm-framework-main/.main-framework/AI_CONTEXT.md)
instead of loading broad documentation sets.

Do not load these by default unless the task explicitly needs them:

- `docs/decisions/`
- `docs/examples/`
- `docs/variants/`
- `archive/`

## 5. Add deeper references only when needed

- contracts or schemas: [software-reference.md](/home/matt/Coding/dadm-framework-main/.main-framework/docs/software-reference.md)
- automated checks: [modules.md](/home/matt/Coding/dadm-framework-main/.main-framework/framework/core/modules.md)
- terminology lookup: [glossary.md](/home/matt/Coding/dadm-framework-main/.main-framework/docs/glossary.md)
