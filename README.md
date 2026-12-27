# Essential Skill

A portable orchestration framework for AI coding agents. It combines risk-scaled planning, reusable subagent roles, centrally managed skills, project memory, permission tooling, verification and safe Git practices.

## Architecture

``text
Essential_Skill/
├── AGENT.md                         # Canonical operating handbook
├── AGENTS.md                        # Compatibility pointer
├── README.md
├── SKILL.md                         # Legacy root skill entrypoint
├── .agents/
│   ├── README.md
│   ├── agents/                      # Reusable subagent role definitions
│   │   ├── planner.md
│   │   ├── researcher.md
│   │   ├── implementer.md
│   │   ├── test-engineer.md
│   │   ├── documentation.md
│   │   └── reviewer.md
│   └── skills/
│       ├── essential-skill/
│       │   ├── SKILL.md
│       │   └── scripts/
│       │       ├── context.py
│       │       └── find_skills.py
│       └── doc-manager/
│           ├── SKILL.md
│           ├── README.md
│           ├── assets/
│           └── scripts/doc_manager.py
├── scripts/                         # Backwards-compatible wrappers
└── doc_manager_skill/               # Backwards-compatible wrappers
``

## Task tiers

| Tier | Typical scope | Workflow |
|---|---|---|
| **S — Direct** | One small, obvious, low-risk change | Inspect, edit, verify and report |
| **M — Planned** | 2–5 files or meaningful logic in one area | Research, approved plan, at least 2 distinct workers, integrate, verify, update memory and commit |
| **L — Orchestrated** | 6+ files, multiple areas, broad refactor or high risk | Approved wave plan, at least 5 distinct workers, integrate, independently review, verify, update memory and commit |

Classify using risk as well as file count. Do not spawn workers for busywork or downgrade a task after presenting its plan.

## Reusable subagents

Role definitions live in `.agents/agents/`:

| Agent | Responsibility |
|---|---|
| Planner | Decomposes work, maps dependencies and assigns file ownership; does not implement |
| Researcher | Investigates repository architecture and authoritative sources |
| Implementer | Makes assigned changes and verifies them |
| Test Engineer | Designs and runs tests, edge cases and regression checks |
| Documentation Specialist | Updates user and developer documentation |
| Reviewer | Independently audits the plan, diff, scope and verification evidence |

These files define portable roles, not an execution runtime. The orchestrator must use the host platform's native subagent mechanism and pass role instructions when automatic discovery is unavailable.

## Skills

- **essential-skill** — task sizing, approval, parallel worker orchestration, verification, project memory and safe Git.
- **doc-manager** — initialization, context assembly, skill discovery, permission checks, hooks, model tiers, source recommendations and validation.

Doc Manager treats `.agents/agents/` and `.agents/skills/` as first-class project locations and retains compatibility with `.claude/` and `skills/`.

## Installation

### Add to an existing project

Clone this repository beside the target project, then copy the agent configuration and root instructions into the target project.

**Linux / macOS**
``bash
git clone https://github.com/Ashwin312007/Essential_Skill.git .agent-framework
cp -R .agent-framework/.agents .
cp .agent-framework/AGENT.md .
cp .agent-framework/AGENTS.md .
``

**Windows PowerShell**
``powershell
git clone https://github.com/Ashwin312007/Essential_Skill.git .agent-framework
Copy-Item .agent-framework\.agents .\.agents -Recurse
Copy-Item .agent-framework\AGENT.md .
Copy-Item .agent-framework\AGENTS.md .
``

Initialize and validate:

``bash
python .agents/skills/doc-manager/scripts/doc_manager.py init
python .agents/skills/doc-manager/scripts/doc_manager.py validate
python .agents/skills/doc-manager/scripts/doc_manager.py context
``

Initialization creates missing scaffold files only; it does not overwrite existing root instructions or settings.

### Install as shared skills

For agents that load user-level skills, copy the desired skill directories into the configured skill folder. Example for Claude Code:

``bash
mkdir -p ~/.claude/skills
cp -R .agents/skills/essential-skill ~/.claude/skills/essential-skill
cp -R .agents/skills/doc-manager ~/.claude/skills/doc-manager
``

For Gemini CLI and other clients, use that client's documented skill directory. Skill format is portable, but discovery paths and subagent APIs differ.

## Commands

Run from the project root.

| Command | Purpose |
|---|---|
| `python .agents/skills/doc-manager/scripts/doc_manager.py init` | Create missing project scaffolding |
| `python .agents/skills/doc-manager/scripts/doc_manager.py context` | Assemble instructions, roles, skills and settings |
| `python .agents/skills/doc-manager/scripts/doc_manager.py discover` | Rank skills for the project |
| `python .agents/skills/doc-manager/scripts/doc_manager.py sources` | List documentation sources |
| `python .agents/skills/doc-manager/scripts/doc_manager.py validate` | Validate the harness |

Permission and hook examples:

``bash
python .agents/skills/doc-manager/scripts/doc_manager.py check --tool Bash --input "git push origin main"
python .agents/skills/doc-manager/scripts/doc_manager.py hook PostToolUse --tool Edit --input "src/app.py"
python .agents/skills/doc-manager/scripts/doc_manager.py tier medium
``

Project memory and skill discovery:

``bash
python .agents/skills/essential-skill/scripts/context.py init --ws .
python .agents/skills/essential-skill/scripts/context.py show --ws .
python .agents/skills/essential-skill/scripts/find_skills.py /path/to/workspace
``

Python 3.8 or newer is required. The scripts use the standard library only.

## Orchestration workflow

1. Read `AGENT.md` and project-specific instructions.
2. Inspect repository state, conventions and durable project memory.
3. Classify the task as S, M or L.
4. For M/L, research the relevant stack, prepare a file-locked plan and request approval.
5. Load only the role definitions and skills relevant to each worker.
6. Launch independent workers together; schedule dependent work in later waves.
7. Collect receipts, integrate outputs and run end-to-end checks.
8. For L tasks, request an independent review from a fresh worker.
9. Update durable project memory when useful.
10. Stage explicit paths and prepare a Conventional Commit. Ask before every push.

## Compatibility and limitations

- `.agents/agents/` stores portable Markdown roles. Coding tools do not necessarily auto-discover this path; configure the tool or pass role instructions explicitly.
- `.agents/skills/` is recognized by this repository's Doc Manager. Other agents may require another installation path.
- `.claude/settings.json` remains the optional location for permission and hook configuration. The portable folder does not replace native tool settings.
- Permission checks are advisory unless the agent runs them before the action. Platforms without hooks must follow the protocol manually.
- Repo-map scanning is lightweight rather than a full language parser; it may miss complex symbols and skips oversized files.
- Skill matching is heuristic. Review matches before loading them.
- Actual subagent execution depends on the host platform's native APIs and available models.

## Backwards compatibility

The previous root `scripts/` and `doc_manager_skill/` paths remain as thin wrappers or pointers.

## License

MIT. See [LICENSE](LICENSE).