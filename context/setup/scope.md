# Scope Declaration

Anything not listed here is off limits by default. Any write outside this declaration
requires explicit approval before proceeding.

## Allowed paths

- `src/` — all UI and state-machine source code
- `requirements.txt` — dependency file
- `context/` — project context and setup files
- `docs/` — project documentation and decision records
- `archive/` — archived versions of setup artifacts (created on demand)

## Read-only

- `.dadm-main-framework/` — read-only reference; may only be deleted via the
  "Beende Workflow" button trigger, never programmatically

## Off limits

- Everything outside the project folder
- Writing directly to `.dadm-main-framework/` (read-only, see above)
