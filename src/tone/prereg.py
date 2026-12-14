"""Refuse to compute returns unless the pre-registration is committed, unchanged since, and matches the code."""
from __future__ import annotations

import subprocess
from pathlib import Path


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True).stdout.strip()


def check_preregistration(root: Path, window_mode: str) -> None:
    pre = Path(root) / "config" / "preregistration.md"
    if not _git(root, "log", "--oneline", "--", str(pre)):
        raise SystemExit("preregistration.md is not committed - refusing to compute returns")
    if _git(root, "status", "--porcelain", "--", str(pre)):
        raise SystemExit("preregistration.md has uncommitted edits - the rules must not change after the fact")
    if f'WINDOW_MODE = "{window_mode}"' not in pre.read_text(encoding="utf-8"):
        raise SystemExit("WINDOW_MODE does not match preregistration.md")
