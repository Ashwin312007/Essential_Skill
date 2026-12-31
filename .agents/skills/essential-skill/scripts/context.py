#!/usr/bin/env python3
"""Essential Skill context cache: persistent project memory + incremental repo map.

Stores everything in <workspace>/.essential/ so the agent reads a compact summary
instead of re-exploring the codebase every session.

Commands:
  init  [--ws WS]                      create .essential/ with a MEMORY.md template
  show  [--ws WS] [--max N] [--path P] print memory + repo map (refreshes changed files only)
  map   [--ws WS] [--full]             rebuild the repo map (incremental unless --full)
  note  [--ws WS] SECTION TEXT         append one line to a MEMORY.md section
  stale [--ws WS]                      list files changed since the map was built
"""
import argparse, hashlib, json, os, re, subprocess, sys

DIR = ".essential"
SECTIONS = ["Commands", "Architecture", "Conventions", "Gotchas", "Decisions"]
SKIP_DIRS = {".git", DIR, "node_modules", "venv", ".venv", "env", "__pycache__",
             "target", "build", "dist", "out", ".next", ".cache", "coverage"}
CODE_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt",
            ".c", ".h", ".cpp", ".hpp", ".cc", ".cs", ".rb", ".php", ".swift", ".sol"}
TEXT_EXT = CODE_EXT | {".md", ".json", ".toml", ".yaml", ".yml", ".sql", ".sh", ".css", ".html"}
MAX_BYTES = 400_000
SYMBOL_RE = {
    "py": re.compile(r"^(?:async\s+)?(?:def|class)\s+(\w+)"),
    "js": re.compile(r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function\*?\s+(\w+)|class\s+(\w+)|(?:const|let)\s+(\w+)\s*=\s*(?:async\s*)?(?:\(|function|[\w$]+\s*=>))"),
    "go": re.compile(r"^(?:func(?:\s*\([^)]*\))?\s+(\w+)|type\s+(\w+))"),
    "rs": re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|trait|impl)\s+(\w+)"),
    "c":  re.compile(r"^(?:class|struct)\s+(\w+)|^[\w:<>\*&\s]+?\s\**(\w+)\s*\([^;]*$"),
}
LANG = {".py": "py", ".js": "js", ".jsx": "js", ".ts": "js", ".tsx": "js", ".go": "go",
        ".rs": "rs", ".c": "c", ".h": "c", ".cpp": "c", ".hpp": "c", ".cc": "c",
        ".java": "c", ".kt": "c", ".cs": "c"}

TEMPLATE = """# Project Memory
<!-- Durable facts only. Keep under ~80 lines. Edit or delete stale lines; don't just append. -->
""" + "".join(f"\n## {s}\n" for s in SECTIONS)


def p(ws, *parts):
    return os.path.join(ws, DIR, *parts)


def list_files(ws):
    try:
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ws,
                             capture_output=True, text=True, check=True).stdout
        files = [f for f in out.splitlines() if f and not f.startswith(DIR + "/")]
        if files:
            return sorted(files)
    except Exception:
        pass
    files = []
    for root, dirs, names in os.walk(ws):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for n in names:
            files.append(os.path.relpath(os.path.join(root, n), ws).replace(os.sep, "/"))
    return sorted(files)


def fingerprint(path):
    # content hash: timestamps miss same-size edits made within one tick
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def symbols(path, ext):
    rx = SYMBOL_RE.get(LANG.get(ext, ""))
    if not rx:
        return []
    found = []
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                if line[:1] in (" ", "\t"):   # top-level only
                    continue
                m = rx.match(line)
                if m:
                    name = next((g for g in m.groups() if g), None)
                    if name and name not in found and name not in {"if", "for", "while", "switch", "return"}:
                        found.append(name)
                if len(found) >= 12:
                    break
    except OSError:
        pass
    return found


def count_lines(path):
    try:
        with open(path, "rb") as f:
            return sum(1 for _ in f)
    except OSError:
        return 0


def load_cache(ws):
    try:
        with open(p(ws, "map_cache.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def build_map(ws, full=False):
    os.makedirs(p(ws), exist_ok=True)
    cache = {} if full else load_cache(ws)
    new, changed = {}, []
    for rel in list_files(ws):
        ext = os.path.splitext(rel)[1].lower()
        if ext not in TEXT_EXT:
            continue
        absf = os.path.join(ws, rel)
        if not os.path.isfile(absf) or os.path.getsize(absf) > MAX_BYTES:
            continue
        fp = fingerprint(absf)
        old = cache.get(rel)
        if old and old.get("fp") == fp:
            new[rel] = old
            continue
        changed.append(rel)
        new[rel] = {"fp": fp, "lines": count_lines(absf), "sym": symbols(absf, ext)}
    with open(p(ws, "map_cache.json"), "w", encoding="utf-8") as f:
        json.dump(new, f, separators=(",", ":"))
    lines, cur_dir = [], None
    for rel in sorted(new, key=lambda r: os.path.split(r)):
        d, name = os.path.split(rel)
        if d != cur_dir:
            lines.append(f"{d or '.'}/")
            cur_dir = d
        e = new[rel]
        sym = f" :: {', '.join(e['sym'])}" if e["sym"] else ""
        lines.append(f"  {name} ({e['lines']}){sym}")
    digest = hashlib.sha1("\n".join(lines).encode()).hexdigest()[:8]
    with open(p(ws, "repo_map.md"), "w", encoding="utf-8") as f:
        f.write(f"# Repo map  files={len(new)}  id={digest}\n" + "\n".join(lines) + "\n")
    return changed, len(new)


def cmd_init(ws):
    os.makedirs(p(ws), exist_ok=True)
    mem = p(ws, "MEMORY.md")
    if not os.path.exists(mem):
        with open(mem, "w", encoding="utf-8") as f:
            f.write(TEMPLATE)
        print(f"created {mem}")
    else:
        print(f"exists  {mem}")
    gi = p(ws, ".gitignore")
    if not os.path.exists(gi):
        with open(gi, "w", encoding="utf-8") as f:
            f.write("map_cache.json\nrepo_map.md\nplan.md\n")   # MEMORY.md stays tracked so the team shares it
    changed, n = build_map(ws, full=True)
    print(f"mapped  {n} files")


def cmd_show(ws, max_lines, path):
    if not os.path.isdir(p(ws)):
        print("No .essential/ yet. Run: context.py init")
        return
    changed, n = build_map(ws)
    try:
        with open(p(ws, "MEMORY.md"), encoding="utf-8") as f:
            mem = [l for l in f.read().splitlines() if l.strip() and not l.startswith("<!--")]
        # drop empty section headers to save tokens
        mem = [l for i, l in enumerate(mem)
               if not l.startswith("## ") or (i + 1 < len(mem) and not mem[i + 1].startswith("## "))]
        print("\n".join(mem))
    except OSError:
        print("(no MEMORY.md)")
    print()
    with open(p(ws, "repo_map.md"), encoding="utf-8") as f:
        rows = f.read().splitlines()
    header, body = rows[0], rows[1:]
    if path:
        norm_path = path.replace("\\", "/").rstrip("/")
        keep, on = [], False
        for r in body:
            if not r.startswith("  "):
                folder = r.rstrip("/")
                on = norm_path in (".", "") or folder == norm_path or folder.startswith(norm_path + "/")
            if on:
                keep.append(r)
        body = keep
    print(header + (f"  refreshed={len(changed)}" if changed else ""))
    print("\n".join(body[:max_lines]))
    if len(body) > max_lines:
        print(f"... {len(body) - max_lines} more lines. Narrow with --path <dir>.")


def cmd_note(ws, section, text):
    mem = p(ws, "MEMORY.md")
    if not os.path.exists(mem):
        cmd_init(ws)
    with open(mem, encoding="utf-8") as f:
        lines = f.read().splitlines()
    sec = section.strip().capitalize()
    header = f"## {sec}"
    entry = f"- {text.strip()}"
    if entry in lines:
        print("already noted")
        return
    if header not in lines:
        lines += ["", header]
    i = lines.index(header) + 1
    while i < len(lines) and not lines[i].startswith("## "):
        i += 1
    while i > 0 and not lines[i - 1].strip():
        i -= 1
    lines.insert(i, entry)
    with open(mem, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"noted under {header}")


def cmd_stale(ws):
    cache = load_cache(ws)
    if not cache:
        print("no map yet")
        return
    stale = []
    for rel, e in cache.items():
        absf = os.path.join(ws, rel)
        if not os.path.isfile(absf) or fingerprint(absf) != e["fp"]:
            stale.append(rel)
    print("\n".join(stale) if stale else "map is fresh")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("init", "show", "map", "note", "stale"):
        s = sub.add_parser(name)
        if name == "note":
            s.add_argument("section")
            s.add_argument("text")
        s.add_argument("--ws", default=os.getcwd(), help="workspace (default: cwd)")
        if name == "show":
            s.add_argument("--max", type=int, default=250)
            s.add_argument("--path", default="")
        if name == "map":
            s.add_argument("--full", action="store_true")
    a = ap.parse_args()
    ws = os.path.abspath(a.ws)
    if not os.path.isdir(ws):
        ap.error(f"not a directory: {ws}")
    if a.cmd == "init":
        cmd_init(ws)
    elif a.cmd == "show":
        cmd_show(ws, a.max, a.path)
    elif a.cmd == "map":
        changed, n = build_map(ws, a.full)
        print(f"mapped {n} files, refreshed {len(changed)}")
    elif a.cmd == "note":
        cmd_note(ws, a.section, a.text)
    elif a.cmd == "stale":
        cmd_stale(ws)


if __name__ == "__main__":
    sys.exit(main())
