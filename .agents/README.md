# Agent and skill configuration

This directory contains the portable agent layer for Essential Skill.

- `agents/` contains reusable role definitions. The orchestrator selects a role and passes it to a native subagent runtime.
- `skills/` contains task-specific instructions and supporting scripts. Each skill has a `SKILL.md` entrypoint.
- Root `AGENT.md` defines the shared operating handbook. Root `AGENTS.md` points compatible tools to that handbook.

These files are not a subagent runtime. Host tools differ in how they discover roles and spawn workers; explicitly load the required role file when automatic discovery is unavailable.

## Add an agent

Create `agents/<role>.md` with a mission, inputs, responsibilities, restrictions, deliverable and completion criterion. Keep each role narrow and give every worker explicit file ownership.

## Add a skill

Create `skills/<skill-name>/SKILL.md` with YAML frontmatter containing a unique `name` and specific `description`. Put supporting scripts and assets beside the skill. Update the root README when adding a generally useful skill.

## Task-specific specialist rosters

Do not treat the files in `agents/` as a fixed team that must be spawned for every task. The orchestrator derives specialists from the task domain and workstreams (for example, frontend/backend/accessibility/E2E for web work, or mechanical/embedded/controls/simulation for robotics). Existing role files provide foundations; worker packets specialize them for the current assignment.

Every packet must lock owned files, allowed actions, forbidden actions, interfaces, verification and escalation. Workers cannot expand scope, change protected interfaces or perform commits, pushes, deployments, production writes, destructive actions or secret access without explicit authorization. Domain-specific safety restrictions are mandatory. See the task-adaptive orchestration rules in `.agents/specialist-design.md` and Essential Skill's `SKILL.md`.
