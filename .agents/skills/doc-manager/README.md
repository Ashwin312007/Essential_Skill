# Doc Manager

Doc Manager is the project harness bundled with Essential Skill. It provides a standard-library Python CLI for root-instruction discovery, project context assembly, skill discovery, permission decisions, hooks, model-tier lookup, documentation source recommendations and validation.

## Layout

- `.agents/agents/`: portable role definitions, listed in generated context.
- `.agents/skills/`: first-class project skill directory.
- `AGENT.md`, `AGENTS.md`, `CLAUDE.md`: root instruction candidates, in that priority order.
- `.claude/rules/`, `.claude/commands/`, `.claude/agents/`: supported legacy/native-compatible locations.
- `.claude/settings.json`: optional permissions, protected paths, hooks and model tiers.
- `doc_manager.py`: runtime.

## Requirements

Python 3.8 or newer. No third-party Python packages are required. Supported operating systems: Windows, Linux and macOS.

## Quick start

From the project root:

```bash
python .agents/skills/doc-manager/scripts/doc_manager.py init
python .agents/skills/doc-manager/scripts/doc_manager.py validate
python .agents/skills/doc-manager/scripts/doc_manager.py context
```

`init` creates missing directories and files only. It does not overwrite existing instructions or settings.

## Commands

| Command | Purpose |
|---|---|
| `init` | Create missing root and harness scaffolding |
| `context` | Print root instructions, rules, commands, agent roles, skills and settings |
| `discover` | Rank available skills for the current project |
| `sources` | List relevant official documentation sources |
| `check --tool <Tool> --input <value>` | Return allow, ask or deny |
| `hook <Event> --tool <Tool> --input <value>` | Run configured hooks |
| `tier low\|medium\|high` | Resolve a configured model tier |
| `validate` | Check root instructions, role files, skills and settings |

Use `--workspace <path>` to target another project directory.

## Permission decisions

Defaults are conservative. Unknown actions require confirmation. Denied rules override ask rules, which override allow rules. Force pushes, file access to `.env` files and shell words that name or glob one are denied. The check is advisory, not a sandbox: see [what it cannot catch](SKILL.md#what-the-gate-cannot-catch). Protected paths require confirmation. The agent must run the permission check before the corresponding action; platforms without hooks must follow the protocol manually.

```bash
python .agents/skills/doc-manager/scripts/doc_manager.py check --tool Bash --input "git push origin main"
```

Exit codes: 0 = allow, 1 = ask or warning, 2 = deny or blocked, 3 = configuration error.

**Warning:** hooks in `.claude/settings.json` run as shell commands with your permissions. Review a cloned project's settings before running `hook`.

## Skills and roles

Skill discovery checks project `.agents/skills/` first, then `.claude/skills/` and `skills/`, environment-provided roots and supported user-level skill folders. The first matching skill name wins.

Agent role files in `.agents/agents/` are surfaced in context. Doc Manager does not execute agents or choose a fixed worker roster. For Essential Skill workflows, the orchestrator derives task-specific specialists from the task domain and workstreams, then uses the role files as foundations and supplies each worker with a scoped packet and domain-specific restrictions. The orchestrator must use the host platform's native subagent API.

## Compatibility

The legacy `doc_manager_skill/` directory remains as a thin compatibility entrypoint. New development should use `.agents/skills/doc-manager/`.

The runtime retains `.claude/` support for existing projects and native tool conventions. The portable `.agents/` folder does not replace a coding tool's own settings or permission system.