#!/usr/bin/env python3
"""Publish this local glitch-purple folder to the WIC-web repository.

The local `glitch-purple/` folder is the single working copy. This script
clones `Tianci-Sky/WIC-web` into a temporary directory, replaces its
`glitch-purple/` folder with the current working copy (excluding build/tool
artifacts listed in .gitignore), commits and pushes the change, then removes
the temporary directory. Nothing extra is left in the workspace.

Usage:
    python tools/publish_wic_web.py "docs: update roadmap"

Requires: Python 3.10+ (standard library only) and `git` on PATH with stored
GitHub credentials for the WIC-web remote.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REMOTE = "https://github.com/Tianci-Sky/WIC-web.git"
BRANCH = "main"
REPO_SUBDIR = "glitch-purple"

EXCLUDE_DIRS = {
    ".git",
    ".venv",
    ".vscode",
    ".idea",
    "Packages",
    "__pycache__",
    "backups",
    "build",
}
EXCLUDE_FILES = {
    ".DS_Store",
    "Packages.lock",
    "Thumbs.db",
    "desktop.ini",
    "sourcemap.json",
}
EXCLUDE_SUFFIXES = {
    ".log",
    ".pyc",
    ".pyo",
    ".rbxm",
    ".rbxmx",
    ".rbxl",
    ".rbxlx",
    ".tmp",
}


def _ignore(directory: str, names: list[str]) -> set[str]:
    """Return names to skip when copying, mirroring .gitignore."""
    ignored: set[str] = set()
    for name in names:
        path = Path(directory) / name
        if path.is_dir():
            if name in EXCLUDE_DIRS:
                ignored.add(name)
        elif name in EXCLUDE_FILES or path.suffix.lower() in EXCLUDE_SUFFIXES:
            ignored.add(name)
    return ignored


def _run(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    print(">", " ".join(args))
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        check=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def publish(message: str) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if shutil.which("git") is None:
        print("錯誤：找不到 git，請先安裝並加入 PATH。", file=sys.stderr)
        return 1
    if not (ROOT / "docs").is_dir():
        print(f"錯誤：{ROOT} 不像 glitch-purple 資料夾（找不到 docs/）。", file=sys.stderr)
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="wic-web-publish-"))
    repo = tmp / "repo"
    try:
        _run(["git", "clone", "--depth", "1", "--branch", BRANCH, REMOTE, str(repo)])
        target = repo / REPO_SUBDIR
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(ROOT, target, ignore=_ignore)

        _run(["git", "add", "-A"], cwd=repo)
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(repo),
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout.strip()
        if not status:
            print("WIC-web 已是最新，沒有需要提交的變更。")
            return 0
        changed = [line for line in status.splitlines() if line.strip()]
        print(f"變更檔案數：{len(changed)}")
        for line in changed[:20]:
            print("  ", line)
        if len(changed) > 20:
            print(f"   … 其餘 {len(changed) - 20} 項")
        _run(["git", "commit", "-m", message], cwd=repo)
        _run(["git", "push", "origin", f"HEAD:{BRANCH}"], cwd=repo)
        print(f"已推送到 {REMOTE}（{BRANCH}）。")
        return 0
    except subprocess.CalledProcessError as exc:
        print(f"錯誤：git 指令失敗（exit {exc.returncode}）。", file=sys.stderr)
        return exc.returncode or 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="同步本地 glitch-purple 到 GitHub 的 WIC-web/glitch-purple 並 push。"
    )
    parser.add_argument(
        "message",
        nargs="?",
        default="docs: sync glitch-purple",
        help="git commit 訊息（預設：docs: sync glitch-purple）",
    )
    args = parser.parse_args(argv)
    return publish(args.message)


if __name__ == "__main__":
    sys.exit(main())
