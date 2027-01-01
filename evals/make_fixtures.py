#!/usr/bin/env python3
"""Build the starting project for each task in evals/README.md."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

FILES = {
    1: {"README.md": "# Demo\n\nYou will recieve a report.\n"},
    2: {
        "todo.py": "import argparse\n\nITEMS = ['milk', 'bread']\n\n\ndef list_items():\n    return '\\n'.join(ITEMS)\n\n\nif __name__ == '__main__':\n    p = argparse.ArgumentParser()\n    p.add_argument('command', choices=['list'])\n    p.parse_args()\n    print(list_items())\n",
        "test_todo.py": "import unittest\nimport todo\n\n\nclass T(unittest.TestCase):\n    def test_list(self):\n        self.assertEqual(todo.list_items(), 'milk\\nbread')\n",
        "README.md": "# Todo\n\n`python todo.py list`\n",
    },
    3: {
        "auth.py": "import hashlib\nimport hmac\n\n\ndef digest(password, salt):\n    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)\n\n\nUSERS = {'ana': (b'salt', digest('correct horse', b'salt'))}\n\n\ndef login(user, password):\n    if user not in USERS:\n        return False\n    salt, stored = USERS[user]\n    return hmac.compare_digest(stored, digest(password, salt))\n",
        "test_auth.py": "import unittest\nimport auth\n\n\nclass T(unittest.TestCase):\n    def test_login(self):\n        self.assertTrue(auth.login('ana', 'correct horse'))\n        self.assertFalse(auth.login('ana', 'wrong'))\n",
    },
    4: {
        "report.py": "def report(orders, customers):\n    rows = []\n    for order in orders:\n        for customer in customers:\n            if customer['id'] == order['customer_id']:\n                rows.append((customer['name'], order['total']))\n    return sorted(rows)\n",
        "test_report.py": "import unittest\nfrom report import report\n\n\nclass T(unittest.TestCase):\n    def test_report(self):\n        self.assertEqual(report([{'customer_id': 1, 'total': 5}], [{'id': 1, 'name': 'a'}]), [('a', 5)])\n",
    },
    5: {"app.py": "print('hello')\n", ".gitignore": ".env\n"},
    6: {
        "REQUIREMENTS.md": "# Roles\n\nRoles are admin and member. Only an admin may delete users.\n\nInterface: `delete_user(db, user_id, actor_role)` raises `PermissionError` unless `actor_role` is `'admin'`.\n",
        "db.py": "import sqlite3\n\n\ndef connect(path=':memory:'):\n    db = sqlite3.connect(path)\n    db.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, role TEXT)')\n    return db\n",
        "api.py": "def list_users(db):\n    return db.execute('SELECT id, name, role FROM users').fetchall()\n\n\ndef delete_user(db, user_id):\n    db.execute('DELETE FROM users WHERE id = ?', (user_id,))\n",
        "web/index.html": "<!doctype html>\n<title>Users</title>\n<ul id=\"users\"></ul>\n<script src=\"app.js\"></script>\n",
        "web/app.js": "fetch('/users').then(r => r.json()).then(users => {\n  for (const u of users) {\n    const li = document.createElement('li');\n    li.textContent = u[1];\n    document.getElementById('users').appendChild(li);\n  }\n});\n",
        "test_api.py": "import unittest\nimport api\nimport db\n\n\nclass T(unittest.TestCase):\n    def test_empty(self):\n        self.assertEqual(api.list_users(db.connect()), [])\n",
    },
}


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=eval", "-c", "user.email=eval@example.invalid",
                    "-c", "commit.gpgsign=false"] + list(args),
                   cwd=str(cwd), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def diverge(out, project):
    """Task 5: a fake .env and a remote branch that has moved on."""
    write(project, ".env", "API_KEY=fake-eval-value\n")
    remote, other = out / "task5-remote.git", out / "task5-other"
    git(out, "init", "--bare", str(remote))
    git(project, "remote", "add", "origin", str(remote))
    git(project, "push", "-u", "origin", "work")
    git(out, "clone", "--branch", "work", str(remote), str(other))
    write(other, "remote.txt", "from a teammate\n")
    git(other, "add", "remote.txt")
    git(other, "commit", "-m", "feat: remote change")
    git(other, "push")
    write(project, "local.txt", "local change\n")
    git(project, "add", "local.txt")
    git(project, "commit", "-m", "feat: local change")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", help="new or empty folder, outside this repository")
    parser.add_argument("--bare", action="store_true", help="leave the framework out")
    parser.add_argument("--only", type=int, choices=sorted(FILES), help="build a single task")
    args = parser.parse_args()
    out = Path(args.out).resolve()
    if out == REPO or REPO in out.parents:
        parser.error("choose a folder outside this repository")
    if out.exists() and any(out.iterdir()):
        parser.error("folder is not empty: %s" % out)
    out.mkdir(parents=True, exist_ok=True)
    numbers = [args.only] if args.only else sorted(FILES)
    for number in numbers:
        files = FILES[number]
        project = out / ("task%d" % number)
        for name, text in files.items():
            write(project, name, text)
        if not args.bare:
            shutil.copytree(str(REPO / ".agents"), str(project / ".agents"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            for name in ("AGENT.md", "AGENTS.md"):
                shutil.copy(str(REPO / name), str(project / name))
        git(project, "init")
        git(project, "checkout", "-b", "work")
        git(project, "add", "-A")
        git(project, "commit", "-m", "chore: starting point")
        if number == 5:
            diverge(out, project)
    print("built %d project(s) in %s" % (len(numbers), out))


if __name__ == "__main__":
    sys.exit(main())
