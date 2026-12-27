# Project Agent Handbook

> Complete project-specific details. Keep this root handbook concise and put detailed domain rules in scoped instruction files or skills.

## Project
- **Purpose:** [What the project does]
- **Primary users:** [Who uses it]
- **Status:** [Prototype / production / maintenance]

## Architecture
- **Stack and versions:** [Languages, frameworks and runtime versions]
- **Entry points:** [Main executable, application entry or launch files]
- **Key directories:** [Short directory map]
- **Data flow:** [How main components communicate]

## Working rules
1. Inspect repository state and existing conventions before planning.
2. Read this handbook and all applicable project-specific instructions.
3. Research authoritative documentation for non-trivial technical work.
4. For medium and large work, present a scope-locked plan and wait for explicit approval before editing.
5. Ask when a material requirement is unclear; do not guess.
6. Make the smallest change that meets the request. Do not refactor unrelated code or add dependencies without approval.
7. Protect secrets, user data, generated files and production configuration.
8. Verify relevant behavior with real commands and report actual results.
9. Review the final diff for scope and accidental changes.

## Commands
- **Setup:** [Command]
- **Run:** [Command]
- **Test:** [Command]
- **Lint / format:** [Command]
- **Build:** [Command]

## Constraints
- **Compatibility:** [Operating systems, hardware and runtime versions]
- **Performance:** [Relevant limits]
- **Security:** [Relevant requirements]
- **Protected paths:** [Paths requiring extra approval]

## Completion criteria
A task is complete only when the requested behavior is implemented, relevant checks pass, no unrelated files are changed, and the final report lists evidence.