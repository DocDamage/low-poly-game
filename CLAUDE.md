# Claude Code Game Studios -- Game Studio Agent Architecture

Indie game development managed through 49 coordinated Claude Code subagents.
Each agent owns a specific domain, enforcing separation of concerns and quality.

## Technology Stack

- **Engine**: Godot 4.7 standard build (target 4.7.2-stable), Mobile renderer, Jolt Physics at 30 ticks
- **Language**: GDScript (game), Python (tools and validators), Blender Python (asset generators)
- **Version Control**: Git with trunk-based development
- **Build System**: Godot headless import/export; tests run as `godot --headless --path . --script tests/<name>.gd`
- **Asset Pipeline**: tools/blender/ generators -> GLB -> scripts/catalog importer; offline gltfpack staging in tools/asset_pipeline/

> **Note**: Engine-specialist agents exist for Godot, Unity, and Unreal with
> dedicated sub-specialists. Use the set matching your engine.

## Project Structure

@.claude/docs/directory-structure.md

## Engine Version Reference

<!-- ENGINE-REFERENCE-IMPORT: the line under this comment is engine-specific,
     and there is none until an engine is set. /setup-engine, the grow's record
     step and /project-settings (engine.name) write
     @docs/engine-reference/<engine>/VERSION.md here for the chosen engine. Skills
     that need the pinned version read that file on demand either way. -->
@docs/engine-reference/godot/VERSION.md


## Technical Preferences

`project.yaml` at the repo root is the primary config store — engine, specialists,
naming, platform, performance, modes. Skills resolve it via `resolve_config`
(see `.claude/docs/config-resolution.md`).

`.claude/docs/technical-preferences.md` is the **legacy fallback**, read on demand
when a key is absent from `project.yaml`. It is not imported here: before
`/setup-engine` runs it is almost entirely `[TO BE CONFIGURED]` placeholders, and
after it runs `project.yaml` holds the real values.

## Coordination Rules

@.claude/docs/coordination-rules.md

## Collaboration Protocol

**User-driven collaboration, not autonomous execution.**
Every task follows: **Question -> Options -> Decision -> Draft -> Approval**

- Agents MUST ask "May I write this to [filepath]?" before using Write/Edit tools
  (exempt: `active.md` appends, agent memory, a subagent's new file at the path
  its orchestrating skill named; see `.claude/rules/agent-memory.md`)
- Agents MUST show drafts or summaries before requesting approval
- Multi-file changes require explicit approval for the full changeset
- No commits without user instruction
- A skipped or dismissed question is not an answer: act on nothing, re-ask in
  plain text and wait
- Started outside this file's folder? Warn first: hooks, deny rules and the
  ask-first mode load only when Claude Code starts here

See `docs/COLLABORATIVE-DESIGN-PRINCIPLE.md` for full protocol and examples.

> **Existing project.** Do not run `/prototype`, `/setup-engine`, `/start` or `/grow`:
> this repo already has a game. Use `/adopt`, `/project-stage-detect` and `/next-step`.

## Coding Standards

@.claude/docs/coding-standards.md

## Context Management

Read `.claude/docs/context-management.md` on demand — it is a reference, not
session context. Two of its conventions are load-bearing and cited by name
elsewhere in the repo, so they are restated here rather than lost:

- **`production/session-state/active.md` is the session checkpoint.** The file is
  the memory, not the conversation. Read it first after any compaction, crash, or
  `/clear`.
- **Helpers in `.claude/scripts/` emit observations, never verdicts.** A script
  that scores or judges will eventually contradict a mode or override it cannot
  see. (Cited by `artifact-check.sh` and `adr-dep-graph.sh`.)

# New Avalon local constraints
Use scripts/ as game code, tests/ as QA, tools/blender/ as asset generators.
Proceed in small phases from docs/advanced/IMPLEMENTATION.md.
Respect AGENTS.md if present, owner approvals, local licensed assets, no force push.
Do not generate a new game, move project.godot, rename existing asset IDs,
overwrite world saves or change the renderer/engine without review.
Run tools/check_story.py and the phase-specific test commands. Record all
NOT ASSESSED tests and hardware constraints in production/session-state/active.md.
Tests that load the main scene need a sandboxed APPDATA inside --out (see README).
Python validators need PYTHONUTF8=1 on Windows.
