# Security

## Reporting

Please report vulnerabilities privately through the repository's **Security** tab ("Report a vulnerability"). If that button is missing, open an issue asking for a private contact, without details.

## What is in scope

`doc_manager.py check` is an advisory gate, not a sandbox. A way to get `allow` for a destructive command, or to read `.env` through a file tool or a command that names or globs it, is worth reporting. The [documented limits](.agents/skills/doc-manager/SKILL.md#what-the-gate-cannot-catch), such as a script that force-pushes internally, are expected.

## Running untrusted projects

Hooks in `.claude/settings.json` run as shell commands with your permissions. Read a cloned project's settings before running them.
