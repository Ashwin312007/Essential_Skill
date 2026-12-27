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