version: 1
status: approved
date: 2026-03-26
closed: 2026-03-27
notes: M1–M4 alle abgeschlossen. Nachfolger: MILESTONE_PLAN_V2.md
basis: projectbrief.md + boundaries.md + ui-plan.md

---

# Milestone Plan — DADM Showcase UI

## M1 — Foundation: Scaffold, State Machine, Main Window

**goal:** Establish a runnable PySide6 application with a working state machine and the
main window shell (dark theme, sidebar, state display).

**scope:**
- `src/main.py`
- `src/state_machine.py`
- `src/ui/main_window.py`
- `src/ui/widgets/sidebar.py`
- `requirements.txt`

**constraints:**
- No screen content yet beyond placeholder widgets.
- No file I/O yet.

**deliverables:**
- App launches without errors.
- State machine covers all 9 states and all events with correct transitions.
- Main window: dark background, light text, title "DAD-M Framework", left sidebar,
  state display, stacked placeholder area.
- Sidebar highlights the active screen.

**acceptance criteria:**
- `python src/main.py` starts without traceback.
- Manual state transitions fire correctly in unit-style smoke test.
- Sidebar `set_active()` updates highlighting correctly.

**risks and assumptions:**
- PySide6 installation available or installable — low
- Sidebar item list is final as per ui-plan.md — assumed stable

**dependencies:** none

**priority:** P1

---

## M2 — Setup Flow: Start → Projektbrief → Boundaries → Milestones

**goal:** Implement the four Setup screens with all required fields, button logic,
and file-system write actions for `context/setup/`.

**scope:**
- `src/ui/screens/start_screen.py`
- `src/ui/screens/projektbrief_screen.py`
- `src/ui/screens/boundaries_screen.py`
- `src/ui/screens/milestones_screen.py`
- File writes: `context/setup/projectbrief.md`, `context/setup/boundaries.md`
- Archive writes: `archive/` (on setup change)

**constraints:**
- Buttons follow the enable/disable logic from ui-plan.md exactly.
- "Starte Projekt" only enabled after folder selection.
- "Boundaries festlegen" only enabled when all Projektbrief fields are filled.
- "Erstelle Milestone Plan" only enabled when all Boundaries fields are filled.

**deliverables:**
- User can navigate Start → Projektbrief → Boundaries → Milestones.
- `projectbrief.md` and `boundaries.md` written to `context/setup/` on save.
- Plan-change and back-navigation archive the correct files.
- State transitions: `START_PROJECT` → `SETUP`, `SETUP_COMPLETED` → `PLAN_REVIEW`,
  `PLAN_APPROVED` fires from Milestones confirm.

**acceptance criteria:**
- Manual walkthrough writes correct files with correct content.
- Archiving on "Projektbrief ändern" moves existing files to `archive/`.
- State display updates on each transition.

**risks and assumptions:**
- File encoding UTF-8 assumed throughout — low
- Folder picker dialog uses PySide6 native dialog — low

**dependencies:** M1

**priority:** P1

---

## M3 — Workflow Screens: Discover, Apply, Deploy, Monitor

**goal:** Implement the four DADM phase screens with input/output display, approval
buttons, and correct state-machine transitions including next-milestone logic.

**scope:**
- `src/ui/screens/phase_screen.py` (generic, parametrized by phase name)
- Instances for DISCOVER, APPLY, DEPLOY, MONITOR
- State transitions: `PHASE_INPUT_APPROVED`, `PHASE_OUTPUT_APPROVED`
- After MONITOR: start next milestone (DISCOVER) or go to COMPLETED

**constraints:**
- Phase names must not be renamed: DISCOVER, APPLY, DEPLOY, MONITOR.
- AI Runtime integration is out of scope — Input/Output areas are display-only text
  fields for now.
- "Zeige Doku" button present on all four phase screens.
- "Beende Workflow" present on all phase screens.

**deliverables:**
- All four phase screens render and navigate correctly.
- "Input freigeben" fires `PHASE_INPUT_APPROVED`.
- "Output bestätigen" fires `PHASE_OUTPUT_APPROVED` and transitions state.
- MONITOR "Output bestätigen" starts next milestone or reaches COMPLETED.
- State display updates on every transition.

**acceptance criteria:**
- Full cycle DISCOVER → APPLY → DEPLOY → MONITOR → COMPLETED completes without error.
- "Zeige Doku" navigates to Doku placeholder (M4 will implement content).
- Sidebar highlights correct phase on each screen.

**risks and assumptions:**
- next-milestone flag (`has_more_milestones`) is set manually for now — low
- Phase screen is generic; parametrized label and title — assumed sufficient

**dependencies:** M2

**priority:** P1

---

## M4 — Support Features: Doku, Human Decision, Beende Workflow, Integration

**goal:** Implement the remaining screens and dialogs, wire "Beende Workflow" across
all screens, and complete end-to-end integration.

**scope:**
- `src/ui/screens/doku_screen.py`
- `src/ui/widgets/human_decision_dialog.py`
- "Beende Workflow" button wired on all non-Start screens
- File write: `docs/decisions/human-decision-[milestone-id]-[phase].md`
- End-to-end smoke test walkthrough

**constraints:**
- Doku screen is read-only.
- Human Decision file format follows `.dadm-main-framework/framework/templates/human-decision-record.md`.
- "Beende Workflow" fires `ABORT_WORKFLOW`, resets UI to Start; scaffold and
  `.dadm-main-framework` remain on disk.

**deliverables:**
- Doku screen shows Input/Output for each phase with "Zurück zum Workflow".
- Human Decision dialog displays last artifact, accepts input, writes file,
  fires `HUMAN_DECISION_SUBMITTED`.
- "Beende Workflow" resets state and returns to Start on all screens.
- Full cycle from Start to Completed runs without errors.

**acceptance criteria:**
- Human Decision file written matches template structure.
- After "Beende Workflow", state is SETUP and Start screen is shown.
- After "Zurück zum Workflow", active phase screen is shown.
- Full cycle (Start → setup → 4 phases → Completed) completes without traceback.

**risks and assumptions:**
- Human Decision template must be read from `.dadm-main-framework` at runtime — medium
  (verify template path before Deploy)

**dependencies:** M3

**priority:** P1
