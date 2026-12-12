#!/usr/bin/env python3
"""Print a minimal, read-only local environment summary for review.

No config files, site data, logs, environment values, URLs or credentials are
collected. Review all output, including the branch name, before sharing it.
"""
from __future__ import annotations

import ast
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command(*args):
    env = os.environ.copy()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    try:
        proc = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return "unavailable"
    return proc.stdout.strip() if proc.returncode == 0 else "unavailable"


def app_version():
    tree = ast.parse((ROOT / "evaluation" / "__init__.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__version__" for t in node.targets):
            try:
                return str(ast.literal_eval(node.value))
            except ValueError:
                return "unavailable"
    return "unavailable"


def main():
    status = command("git", "status", "--porcelain", "--untracked-files=normal")
    print("Review before sharing: branch names may contain private information.")
    print(f"Application version (source): {app_version()}")
    print(f"Git branch: {command('git', 'branch', '--show-current') or '(detached)'}")
    print(f"Git commit: {command('git', 'rev-parse', 'HEAD')}")
    print(f"Worktree: {'unavailable' if status == 'unavailable' else 'modified' if status else 'clean'}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Node: {command('node', '--version')}")
    print(f"Bench: {command('bench', '--version')}")
    print("Site, database, installed apps, migrations, tests and logs: not collected.")


if __name__ == "__main__":
    main()
