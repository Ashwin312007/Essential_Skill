# AGENTS.md

This file is a compatibility entrypoint. Read and follow the canonical operating handbook in [AGENT.md](AGENT.md) before making repository changes.

When orchestration is needed, use role definitions in `.agents/agents/` and relevant skills in `.agents/skills/`. These are portable instructions; invoke workers through the host platform's native subagent mechanism.