# Essential Skill

[![CI](https://github.com/Ashwin312007/Essential_Skill/actions/workflows/ci.yml/badge.svg)](https://github.com/Ashwin312007/Essential_Skill/actions/workflows/ci.yml)

Essential Skill gives AI coding agents a shared way of working that lives in your repository: planning scaled to the size and risk of a task, reusable subagent roles and skills, project memory that survives between sessions, an advisory permission check (a reminder, not a security control), and safe Git habits. It is plain Markdown plus standard-library Python 3.8+, so it is not tied to one agent or vendor.

## Quick start

```sh
git clone https://github.com/Ashwin312007/Essential_Skill.git
cd Essential_Skill
python scripts/find_skills.py .
python .agents/skills/doc-manager/scripts/doc_manager.py check --tool Bash --input "git push --force"
python -m unittest discover -s tests
```

The `doc_manager.py check` line prints `deny` and exits with code 2, which is expected. On Linux and macOS, use `python3` if `python` is not found. To use the framework in your own project, see [Installation](#installation).

## Demo

The permission check, run from the repository root:

```text
$ python .agents/skills/doc-manager/scripts/doc_manager.py check --tool Bash --input "git status"
  "decision": "allow"    (exit code 0)
$ python .agents/skills/doc-manager/scripts/doc_manager.py check --tool Bash --input "git push origin main"
  "decision": "ask"      (exit code 1)
$ python .agents/skills/doc-manager/scripts/doc_manager.py check --tool Bash --input "git push --force"
  "decision": "deny"     (exit code 2)
```

Output is shortened to the decision line.

## Architecture

```text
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
```

## Task tiers

| Tier | Typical scope | Workflow |
|---|---|---|
| **S — Direct** | One small, obvious, low-risk change | Inspect, edit, verify and report |
| **M — Planned** | New behaviour or option, or a contained change over 2–5 files | Short plan, approval, implement, test, update docs |
| **L — Orchestrated** | 6+ files, several areas, or high risk at any size (auth, data, migrations, public API, deployment, hardware) | Wave plan, approval, implement, test, update docs, independent review |

High risk is always L, even in one file. Workers are used only for independent packages; there is no quota beyond one independent reviewer for L. Do not downgrade a task after presenting its plan.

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

## Task-adaptive subagents

The roster changes with the task; do not spawn the same generic agents for every request. The orchestrator identifies the domain and affected layers, selects relevant specialists, and writes a scoped packet for each. Every packet locks writable paths and lists allowed/forbidden actions, interfaces, verification and escalation conditions. All workers are prohibited from unapproved commits, pushes, deployments, production changes, destructive operations and secret access. Domain-specific safety gates apply (for example, no unapproved physical actuation for robotics or production deployment for cloud work). See [specialist design](.agents/specialist-design.md) and the Essential Skill instructions for the full policy.

## Skills

- **essential-skill** — task sizing, approval, optional parallel workers, verification, project memory and safe Git.
- **doc-manager** — initialization, context assembly, skill discovery, permission checks, hooks, model tiers, source recommendations and validation.

Doc Manager treats `.agents/agents/` and `.agents/skills/` as first-class project locations and retains compatibility with `.claude/` and `skills/`.

## Installation

### Add to an existing project

Run these from your project's root. They copy only files you do not already have and report each one they skip. If your project already has `AGENT.md`, `AGENTS.md` or `CLAUDE.md`, no root handbook is copied; to use this one, add its rules to your own file.

**Linux / macOS**
```sh
git clone https://github.com/Ashwin312007/Essential_Skill.git .agent-framework
set -- .agents
if [ ! -e AGENT.md ] && [ ! -e AGENTS.md ] && [ ! -e CLAUDE.md ]; then set -- "$@" AGENT.md AGENTS.md; fi
(cd .agent-framework && find "$@" -type f) | while IFS= read -r f; do
  if [ -e "$f" ] || [ -L "$f" ]; then echo "skipped (exists): $f"
  else mkdir -p "$(dirname "$f")" && cp ".agent-framework/$f" "$f"; fi
done
```

**Windows PowerShell**
```powershell
git clone https://github.com/Ashwin312007/Essential_Skill.git .agent-framework
$src = (Resolve-Path .agent-framework).Path
$files = @(Get-ChildItem (Join-Path $src .agents) -Recurse -File -Force)
if (-not (@('AGENT.md', 'AGENTS.md', 'CLAUDE.md') | Where-Object { Test-Path $_ })) {
  $files += Get-Item (Join-Path $src AGENT.md), (Join-Path $src AGENTS.md)
}
foreach ($file in $files) {
  $rel = $file.FullName.Substring($src.Length + 1)
  if (Test-Path -LiteralPath $rel) { Write-Host "skipped (exists): $rel"; continue }
  $dir = Split-Path $rel
  if ($dir) { New-Item -ItemType Directory -Force $dir | Out-Null }
  Copy-Item -LiteralPath $file.FullName -Destination $rel
}
```

You can delete `.agent-framework` afterwards.

Initialize and validate:

On Linux and macOS, use `python3` if `python` is not found.

```bash
python .agents/skills/doc-manager/scripts/doc_manager.py init
python .agents/skills/doc-manager/scripts/doc_manager.py validate
python .agents/skills/doc-manager/scripts/doc_manager.py context
```

Initialization creates missing scaffold files only; it does not overwrite existing root instructions or settings.

### Install as shared skills

For agents that load user-level skills, copy the desired skill directories into the configured skill folder. Example for Claude Code:

```bash
mkdir -p ~/.claude/skills
cp -R .agents/skills/essential-skill ~/.claude/skills/essential-skill
cp -R .agents/skills/doc-manager ~/.claude/skills/doc-manager
```

OpenCode reads `.agents/skills/` in a project; its user-level folder is `~/.config/opencode/skills/`. Shared installs carry the skills only: the handbook and role files stay project-level and are optional. For Gemini CLI and other clients, use that client's documented skill directory. Skill format is portable, but discovery paths and subagent APIs differ.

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

```bash
python .agents/skills/doc-manager/scripts/doc_manager.py check --tool Bash --input "git push origin main"
python .agents/skills/doc-manager/scripts/doc_manager.py hook PostToolUse --tool Edit --input "src/app.py"
python .agents/skills/doc-manager/scripts/doc_manager.py tier medium
```

Project memory and skill discovery:

```bash
python .agents/skills/essential-skill/scripts/context.py init --ws .
python .agents/skills/essential-skill/scripts/context.py show --ws .
python .agents/skills/essential-skill/scripts/find_skills.py /path/to/workspace
python .agents/skills/essential-skill/scripts/find_skills.py . --all   # also list plugins and MCP servers
```

Python 3.8 or newer is required. The scripts use the standard library only.

### Uninstall

Delete `.agents/`, and `AGENT.md`, `AGENTS.md` if the install created them. `.essential/` and `.claude/` hold your project memory and settings, so check them before deleting.

### Measure it

`python evals/run.py` compares an agent with and without the framework. See [evals](evals/README.md).

### Review settings before running hooks

Hooks in `.claude/settings.json` run as shell commands with your permissions. A cloned project can ship its own settings, so read that file before running `doc_manager.py hook` (or letting an agent run it).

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

The gate treats common tool names (`Bash`, `shell`, `run_command`; `Read`, `read_file`; `Write`, `write_file`; `Edit`, `edit_file`) alike. Agents differ in what they load on their own:

| Agent | Root rules | `.agents/skills/` |
|---|---|---|
| Antigravity CLI 1.6.7 (tested) | loads `AGENTS.md`, not `AGENT.md` | loads it |
| OpenCode (per its docs) | loads `AGENTS.md` | loads it |
| Claude Code (per its docs) | `CLAUDE.md`, or `AGENTS.md` when there is none | not loaded: copy the skills to `.claude/skills/` |

- `.agents/agents/` stores portable Markdown roles. Coding tools do not necessarily auto-discover this path; configure the tool or pass role instructions explicitly.
- `.agents/skills/` is recognized by this repository's Doc Manager. Other agents may require another installation path.
- `.claude/settings.json` remains the optional location for permission and hook configuration. The portable folder does not replace native tool settings.
- Permission checks are advisory, not a sandbox: they only match text, and only when the agent runs them before the action. See [what the gate cannot catch](.agents/skills/doc-manager/SKILL.md#what-the-gate-cannot-catch).
- Repo-map scanning is lightweight rather than a full language parser; it may miss complex symbols and skips oversized files.
- Skill matching is heuristic. Review matches before loading them.
- Actual subagent execution depends on the host platform's native APIs and available models.

## Backwards compatibility

The previous root `scripts/` and `doc_manager_skill/` paths remain as thin wrappers or pointers.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) and [CHANGELOG.md](CHANGELOG.md).

## License

MIT. See [LICENSE](LICENSE).