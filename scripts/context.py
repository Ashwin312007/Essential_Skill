#!/usr/bin/env python3
"""Backward-compatible entrypoint for the canonical Essential Skill context utility."""
from pathlib import Path
import runpy

target = Path(__file__).resolve().parents[1] / ".agents" / "skills" / "essential-skill" / "scripts" / "context.py"
if not target.is_file():
    raise SystemExit(f"Essential Skill context utility not found: {target}")
runpy.run_path(str(target), run_name="__main__")