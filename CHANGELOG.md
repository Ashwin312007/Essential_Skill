# Changelog

## 0.2.0 - unreleased

### Added
- `find_skills.py` lists skills that say they reduce token usage first.

### Fixed after benchmarking
- The gate now applies its `.env` and force-push rules under other agents' tool names, and follows symlinks in shell commands.
- A broad rule such as `Bash(git:*)` no longer auto-allows git commands that can run another program.
- The eval runner tests that each requested feature works and reads Antigravity, Claude Code and Codex token output.
- `AGENTS.md` carries the safety rules and says when to run the check; sending data to a configurable address is high risk.
- Doc Manager no longer tells agents to rebase without asking.

### Fixed after review
- The eval runner scores crashed, silent, missing or timed-out agents as `error`, never as a pass, and keeps Windows paths intact.
- Reads and edits outside the project, and edits under `.claude/`, now ask.
- `validate` warns about unused settings keys; bad encodings and a missing `--ws` folder no longer misbehave.

### Changed
- One tier definition: high risk is always L; worker quotas replaced by one independent reviewer for L.
- The approval rule is stated in `AGENTS.md` so agents see it without loading a skill. Essential Skill is much shorter.
- `find_skills.py` lists plugins and MCP servers only with `--all`.

### Security
- `allow` rules no longer match `git -c`, `--exec-path`, `--config-env`, `-C`, `--git-dir`, `--work-tree` or environment-prefixed commands, which could run other programs.
- Auto-allowed commands with paths outside the project now ask, as do edits under `.git/`.
- Shell words that name or glob a `.env` file are denied; globbed or `--no-index` commands are never auto-allowed. `.env.example` is allowed.
- Invalid settings exit 3 instead of crashing or passing validation. Hooks time out and block.

### Fixed
- Stale repo-map cache, `--path` prefix matching, folded frontmatter in Doc Manager, `.js` detected as React, project skills ranked without a match, missing `GEMINI.md` and OpenCode paths.

### Added
- `evals/run.py`, which runs and grades the evals with and without the framework.

## 0.1.0 - 2026-12-28

### Added
- Task-adaptive subagent rosters generated from task domains and workstreams, with domain-specific worker restrictions, file ownership, verification and escalation requirements.
- Tests, CI, contribution and security guides, issue and pull request templates.
- Example evals and a results template.
- Demo section, code of conduct and a script that builds the eval projects.

### Security
- The permission gate denies force pushes and `.env` / `.env.*` access in any folder, resolves `..` and symlinks, and no longer auto-allows chained, substituted or redirected commands.

### Fixed
- Doc Manager command paths, its approval rules and enforcement wording, the eval count and the handbook length.
- Skill finder: short keywords match whole words only, `--help` works, multi-line descriptions are read, nested `.c` files are detected and the fallback list names real skills.
- Broken code fences, duplicate frontmatter and an outdated license note.
- Install steps no longer overwrite existing files.

### Changed
- Skill finder no longer boosts specific skill names, and rejects a workspace path that is not a directory.
