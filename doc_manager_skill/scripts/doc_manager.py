#!/usr/bin/env python3
"""Backward-compatible entrypoint for the canonical Doc Manager runtime."""
from pathlib import Path
import runpy

target = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "doc-manager" / "scripts" / "doc_manager.py"
if not target.is_file():
    raise SystemExit(f"Doc Manager runtime not found: {target}")
runpy.run_path(str(target), run_name="__main__")