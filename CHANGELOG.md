# Changelog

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
