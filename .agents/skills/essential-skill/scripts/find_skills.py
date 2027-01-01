import argparse
import json
import os
import re
import sys

SKILLS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def detect_project_keywords(workspace_dir):
    keywords = set()

    try:
        root_files = os.listdir(workspace_dir)
    except Exception as e:
        print(f"Error reading workspace directory {workspace_dir}: {e}", file=sys.stderr)
        return keywords

    file_mapping = {
        'package.json': {'javascript', 'node', 'npm', 'yarn'},
        'tsconfig.json': {'typescript', 'ts'},
        'requirements.txt': {'python', 'pip'},
        'pyproject.toml': {'python', 'poetry', 'uv'},
        'pipfile': {'python', 'pipenv'},
        'setup.py': {'python'},
        'cargo.toml': {'rust', 'cargo'},
        'go.mod': {'go', 'golang'},
        'cmakelists.txt': {'c++', 'cpp', 'cmake'},
        'makefile': {'make'},
        'dockerfile': {'docker', 'container'},
        'docker-compose.yml': {'docker', 'container'},
        'firebase.json': {'firebase', 'firestore', 'hosting'},
        'angular.json': {'angular'},
        'next.config.js': {'next.js', 'nextjs', 'react'},
        'next.config.mjs': {'next.js', 'nextjs', 'react'},
        'tailwind.config.js': {'tailwind'},
        'tailwind.config.ts': {'tailwind'},
        'vite.config.js': {'vite', 'react', 'vue'},
        'vite.config.ts': {'vite', 'react', 'vue'},
        'svelte.config.js': {'svelte'},
        'dag': {'airflow'},
    }

    for filename in root_files:
        lowered = filename.lower()
        if lowered in file_mapping:
            keywords.update(file_mapping[lowered])
        if lowered == 'package.json':
            data = _read_json(os.path.join(workspace_dir, filename))
            if isinstance(data, dict):
                deps = {}
                for section in ('dependencies', 'devDependencies'):
                    if isinstance(data.get(section), dict):
                        deps.update(data[section])
                keywords.update(kw for dep, kw in (('react', 'react'), ('next', 'nextjs'), ('vue', 'vue'),
                                                   ('svelte', 'svelte')) if dep in deps)

        _, ext = os.path.splitext(lowered)
        if ext == '.py':
            keywords.add('python')
        elif ext == '.js':
            keywords.add('javascript')
        elif ext == '.jsx':
            keywords.update(['javascript', 'react'])
        elif ext in ('.ts', '.tsx'):
            keywords.update(['typescript', 'react'])
        elif ext == '.rs':
            keywords.add('rust')
        elif ext == '.go':
            keywords.add('go')
        elif ext in ('.cpp', '.hpp', '.cc', '.h'):
            keywords.update(['c++', 'cpp'])
        elif ext == '.c':
            keywords.add('c')
        elif ext == '.cs':
            keywords.update(['c#', 'csharp', 'unity', 'dotnet'])
        elif ext == '.blend':
            keywords.update(['blender', '3d'])
        elif ext == '.sql':
            keywords.update(['sql', 'database', 'postgres', 'mysql', 'sqlite'])
        elif ext in ('.yaml', '.yml'):
            if 'k8s' in lowered or 'kubernetes' in lowered or 'deploy' in lowered:
                keywords.update(['kubernetes', 'k8s', 'yaml'])

    file_count = 0
    for root, dirs, files in os.walk(workspace_dir):
        for d in list(dirs):
            if d.startswith('.') or d in ('node_modules', 'venv', '.venv', 'env', '__pycache__', 'target', 'build', 'dist', 'out'):
                dirs.remove(d)

        for f in files:
            file_count += 1
            if file_count > 300:
                break
            lowered = f.lower()
            _, ext = os.path.splitext(lowered)
            if ext == '.py':
                keywords.add('python')
            elif ext == '.js':
                keywords.add('javascript')
            elif ext == '.jsx':
                keywords.update(['javascript', 'react'])
            elif ext in ('.ts', '.tsx'):
                keywords.update(['typescript', 'react'])
            elif ext == '.rs':
                keywords.add('rust')
            elif ext == '.go':
                keywords.add('go')
            elif ext in ('.cpp', '.hpp', '.cc', '.h'):
                keywords.update(['c++', 'cpp'])
            elif ext == '.c':
                keywords.add('c')
            elif ext == '.cs':
                keywords.update(['c#', 'csharp', 'unity', 'dotnet'])
            elif ext == '.blend':
                keywords.update(['blender', '3d'])
            elif ext == '.sql':
                keywords.update(['sql', 'database'])
            elif ext == '.sol':
                keywords.update(['solidity', 'ethereum', 'smart contract', 'web3'])
            elif ext == '.tf':
                keywords.update(['terraform', 'infrastructure', 'iac'])

        if file_count > 300:
            break

    return keywords


# A skill that says it lowers token use. Plain "token" is not enough: auth
# tokens and design tokens are something else.
TOKEN_SAVING = re.compile(
    r"\b(?:sav|reduc|cut|lower|minimi[sz]|compress|shrink)\w*\s+(?:\w+\s+){0,3}?"
    r"(?:llm\s+|context\s+)?tokens?[\s-]+(?:usage|use|costs?|consumption|spend|count)\b"
    r"|\b(?:sav(?:e|es|ing)|us(?:e|es|ing)\s+(?:(?:far|much|significantly)\s+)?(?:fewer|less))\s+(?:\w+\s+){0,2}?tokens\b"
    r"|\btoken[\s-](?:efficient|efficiency|saving|savings|optimi[sz]\w+)"
    r"|\bcompress\w*\s+(?:the\s+)?context\b|\bcontext\s+compression\b",
    re.IGNORECASE)


def saves_tokens(name, desc):
    return bool(TOKEN_SAVING.search("%s. %s" % (name or "", desc or "")))


def score_text(name, desc, project_keywords):
    score = 0
    matched = []
    name_lower = (name or '').lower()
    desc_lower = (desc or '').lower()
    for kw in project_keywords:
        # Not \b: it would find 'c' in 'C++' or 'C#', and 'js' in 'next.js'.
        pattern = re.compile(r'(?<![\w+#.])' + re.escape(kw) + r'(?![\w+#])')
        if pattern.search(name_lower) or pattern.search(desc_lower):
            score += 2
            matched.append(kw)
        elif len(kw) >= 5 and (kw in name_lower or kw in desc_lower):
            score += 1
            matched.append(kw)
    return score, list(set(matched))


def parse_frontmatter(text):
    """Read top-level 'key: value' pairs, including values spread over several lines.

    Covers the YAML that skill files use (plain, quoted, '>' and '|' values),
    not the whole language.
    """
    fields, key = {}, None
    for line in text.split('\n'):
        match = re.match(r'([A-Za-z_][\w-]*):(?:\s+(.*))?$', line.rstrip())
        if match:
            key = match.group(1).lower()
            fields[key] = [(match.group(2) or '').strip()]
        elif key and (not line.strip() or line[:1] in (' ', '\t')):
            fields[key].append(line.strip())
        else:
            key = None

    metadata = {}
    for key, lines in fields.items():
        first, rest = lines[0], lines[1:]
        if re.match(r'[|>][+\-0-9]*(\s+#.*)?$', first):
            joiner = '\n' if first.startswith('|') else ' '
            value = joiner.join(line for line in rest if line).strip()
        else:
            value = ' '.join(line for line in lines if line)
            if len(value) > 1 and value[0] == value[-1] and value[0] in '"\'':
                value = value[1:-1]
        metadata[key] = value
    return metadata


def parse_skill(skill_dir):
    skill_md_path = os.path.join(skill_dir, 'SKILL.md')
    if not os.path.exists(skill_md_path):
        return None

    try:
        with open(skill_md_path, 'r', encoding='utf-8-sig', errors='ignore') as f:
            content = f.read()
    except Exception:
        return None

    match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not match:
        return None

    metadata = parse_frontmatter(match.group(1))
    name = metadata.get('name') or os.path.basename(skill_dir)
    description = ' '.join(metadata.get('description', '').split())
    return {
        'name': name,
        'description': description,
        'path': skill_md_path,
        'dir_name': os.path.basename(skill_dir),
    }


def _dedup_existing_dirs(candidates):
    seen = set()
    result = []
    for d in candidates:
        if not d or not os.path.isdir(d):
            continue
        real = os.path.realpath(d)
        if real not in seen:
            seen.add(real)
            result.append(d)
    return result


def get_plugin_roots():
    home = os.path.expanduser('~')
    return _dedup_existing_dirs([
        os.path.join(os.path.dirname(SKILLS_DIR), 'plugins'),
        os.path.join(home, '.gemini', 'config', 'plugins'),
        os.path.join(home, '.claude', 'plugins'),
    ])


def get_skill_roots(workspace_dir, plugin_roots):
    home = os.path.expanduser('~')
    candidates = [
        os.path.join(workspace_dir, '.agents', 'skills'),
        os.path.join(workspace_dir, '.claude', 'skills'),
        os.path.join(workspace_dir, 'skills'),
        os.path.join(workspace_dir, '.gemini', 'skills'),
        os.path.join(workspace_dir, '.opencode', 'skills'),
        SKILLS_DIR,
        os.path.join(home, '.agents', 'skills'),
        os.path.join(home, '.claude', 'skills'),
        os.path.join(home, '.gemini', 'config', 'skills'),
        os.path.join(home, '.config', 'opencode', 'skills'),
    ]
    for proot in plugin_roots:
        try:
            for entry in os.listdir(proot):
                candidates.append(os.path.join(proot, entry, 'skills'))
        except OSError:
            pass
    return _dedup_existing_dirs(candidates)


def find_matching_skills(skill_roots, project_keywords):
    if isinstance(skill_roots, str):
        skill_roots = [skill_roots]

    matched_skills = []
    seen_paths = set()
    for parent in skill_roots:
        if not os.path.exists(parent):
            continue
        try:
            entries = os.listdir(parent)
        except OSError:
            continue
        for entry in entries:
            entry_path = os.path.join(parent, entry)
            if not os.path.isdir(entry_path):
                continue
            real_path = os.path.realpath(entry_path)
            if real_path in seen_paths:
                continue
            seen_paths.add(real_path)

            skill_info = parse_skill(entry_path)
            if not skill_info:
                continue

            score, matching_keywords = score_text(skill_info['name'], skill_info['description'], project_keywords)

            skill_info['saves_tokens'] = saves_tokens(skill_info['name'], skill_info['description'])
            if score > 0 or skill_info['saves_tokens']:
                skill_info['score'] = score
                skill_info['matched_by'] = list(set(matching_keywords))
                matched_skills.append(skill_info)

    # token-saving skills first, then by how well they match the project
    matched_skills.sort(key=lambda x: (not x['saves_tokens'], -x['score'], x['name']))
    return matched_skills


def _read_json(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None


def _count_files_in(dirpath, ext=None):
    if not os.path.isdir(dirpath):
        return 0
    try:
        items = os.listdir(dirpath)
    except OSError:
        return 0
    if ext is None:
        return sum(1 for x in items if os.path.isdir(os.path.join(dirpath, x)))
    return sum(1 for x in items if x.lower().endswith(ext))


def find_plugins(plugin_roots, project_keywords):
    plugins = []
    seen = set()
    for root in plugin_roots:
        try:
            entries = sorted(os.listdir(root))
        except OSError:
            continue
        for entry in entries:
            pdir = os.path.join(root, entry)
            if not os.path.isdir(pdir):
                continue
            real = os.path.realpath(pdir)
            if real in seen:
                continue
            seen.add(real)

            name, desc = entry, ''
            for rel in ('.claude-plugin/plugin.json', 'plugin.json', 'gemini-extension.json'):
                data = _read_json(os.path.join(pdir, rel))
                if isinstance(data, dict):
                    name = data.get('name') or name
                    desc = data.get('description') or desc
                    if desc:
                        break

            skills_count = _count_files_in(os.path.join(pdir, 'skills'))
            cmds_count = _count_files_in(os.path.join(pdir, 'commands'), '.md')
            agents_count = _count_files_in(os.path.join(pdir, 'agents'), '.md')
            has_mcp = any(os.path.isfile(os.path.join(pdir, f)) for f in ('.mcp.json', 'mcp_config.json'))

            score, matched = score_text(name, desc, project_keywords)
            plugins.append({
                'name': name,
                'description': desc,
                'path': pdir,
                'skills': skills_count,
                'commands': cmds_count,
                'agents': agents_count,
                'has_mcp': has_mcp,
                'score': score,
                'matched_by': matched,
            })

    plugins.sort(key=lambda x: (x['score'], x['skills']), reverse=True)
    return plugins


def find_mcps(workspace_dir, plugin_roots, project_keywords):
    servers = {}

    def ensure(name, source):
        if name not in servers:
            servers[name] = {
                'name': name,
                'sources': set(),
                'tools': [],
                'instructions': None,
            }
        servers[name]['sources'].add(source)
        return servers[name]

    home = os.path.expanduser('~')
    mcp_cache_dir = os.path.join(home, '.gemini', 'antigravity-cli', 'mcp')
    if os.path.isdir(mcp_cache_dir):
        try:
            for entry in sorted(os.listdir(mcp_cache_dir)):
                sdir = os.path.join(mcp_cache_dir, entry)
                if not os.path.isdir(sdir):
                    continue
                rec = ensure(entry, 'antigravity-mcp')
                try:
                    for f in sorted(os.listdir(sdir)):
                        if f.lower() == 'instructions.md':
                            rec['instructions'] = os.path.join(sdir, f)
                        elif f.lower().endswith('.json'):
                            rec['tools'].append(os.path.splitext(f)[0])
                except OSError:
                    pass
        except OSError:
            pass

    config_candidates = [
        (os.path.join(home, '.gemini', 'antigravity-cli', 'mcp_config.json'), 'gemini-mcp-config'),
        (os.path.join(home, '.gemini', 'settings.json'), 'gemini-settings'),
        (os.path.join(home, '.claude.json'), 'claude-config'),
        (os.path.join(workspace_dir, '.mcp.json'), 'workspace-mcp'),
    ]
    for proot in plugin_roots:
        try:
            for entry in os.listdir(proot):
                pdir = os.path.join(proot, entry)
                for fname in ('.mcp.json', 'mcp_config.json'):
                    fpath = os.path.join(pdir, fname)
                    if os.path.isfile(fpath):
                        config_candidates.append((fpath, f'plugin:{entry}'))
        except OSError:
            pass

    for cfg_path, src in config_candidates:
        data = _read_json(cfg_path)
        if not isinstance(data, dict):
            continue
        mcp_map = data.get('mcpServers')
        if not isinstance(mcp_map, dict) and 'mcpServers' not in data:
            # Some .mcp.json files place servers at top level if each value is a dict with command/url
            if all(isinstance(v, dict) and ('command' in v or 'url' in v or 'type' in v) for v in data.values()):
                mcp_map = data
        if isinstance(mcp_map, dict):
            for sname in mcp_map:
                ensure(sname, src)

    result = []
    for rec in servers.values():
        tool_text = ' '.join(rec['tools'][:20])
        score, matched = score_text(rec['name'], tool_text, project_keywords)
        result.append({
            'name': rec['name'],
            'sources': sorted(rec['sources']),
            'tools': rec['tools'],
            'instructions': rec['instructions'],
            'score': score,
            'matched_by': matched,
        })

    result.sort(key=lambda x: (x['score'], len(x['tools'])), reverse=True)
    return result


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

    parser = argparse.ArgumentParser(description='Recommend skills, plugins and MCP servers for a project.')
    parser.add_argument('workspace', nargs='?', default=os.getcwd(), help='project directory (default: current)')
    parser.add_argument('--all', action='store_true',
                        help='also list plugins and MCP servers (reads agent config files in your home folder)')
    args = parser.parse_args()
    workspace = os.path.abspath(args.workspace)
    if not os.path.isdir(workspace):
        parser.error(f'not a directory: {workspace}')

    print(f"Scanning workspace: {workspace}")
    keywords = detect_project_keywords(workspace)
    print(f"Detected project keywords/technologies: {', '.join(sorted(keywords)) if keywords else 'None'}")

    plugin_roots = get_plugin_roots()
    skill_roots = get_skill_roots(workspace, plugin_roots)
    print(f"Searching skills in {len(skill_roots)} folder(s); primary: {SKILLS_DIR}")

    matches = find_matching_skills(skill_roots, keywords)
    if not matches:
        print("\nNo matching domain-specific skills found. Recommended basic skills:")
        for b in ('essential-skill', 'doc-manager'):
            info = parse_skill(os.path.join(SKILLS_DIR, b))
            if info:
                print(f"- {info['name']}: {info['description']}")
    else:
        print(f"\nFound {len(matches)} matching skills (top 15):")
        for idx, m in enumerate(matches[:15], 1):
            tags = ["saves tokens"] if m['saves_tokens'] else []
            if m['matched_by']:
                tags.append(f"matched: {', '.join(sorted(m['matched_by']))}")
            print(f"{idx}. {m['name']} ({'; '.join(tags)})")
            print(f"   Description: {m['description']}")
            print(f"   Path: file:///{m['path'].replace(os.sep, '/')}")

    plugins = find_plugins(plugin_roots, keywords) if args.all else []
    if plugins:
        print(f"\nInstalled plugins ({len(plugins)}):")
        for idx, p in enumerate(plugins[:15], 1):
            parts = []
            if p['skills']:
                parts.append(f"{p['skills']} skills")
            if p['commands']:
                parts.append(f"{p['commands']} commands")
            if p['agents']:
                parts.append(f"{p['agents']} agents")
            if p['has_mcp']:
                parts.append("MCP")
            meta = f" [{', '.join(parts)}]" if parts else ""
            match_tag = f" (matched: {', '.join(p['matched_by'])})" if p['matched_by'] else ""
            print(f"{idx}. {p['name']}{meta}{match_tag}")
            if p['description']:
                print(f"   Description: {p['description']}")
            print(f"   Path: file:///{p['path'].replace(os.sep, '/')}")

    mcps = find_mcps(workspace, plugin_roots, keywords) if args.all else []
    if mcps:
        print(f"\nAvailable MCP servers ({len(mcps)}):")
        for idx, m in enumerate(mcps[:15], 1):
            tools_info = f" ({len(m['tools'])} tools: {', '.join(m['tools'][:6])}{'...' if len(m['tools']) > 6 else ''})" if m['tools'] else ""
            match_tag = f" (matched: {', '.join(m['matched_by'])})" if m['matched_by'] else ""
            print(f"{idx}. {m['name']}{tools_info}{match_tag}  [{', '.join(m['sources'])}]")
            if m['instructions']:
                print(f"   Instructions: file:///{m['instructions'].replace(os.sep, '/')}")


if __name__ == '__main__':
    main()
