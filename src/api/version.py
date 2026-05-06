"""Resolve the running app's version label.

Order of resolution:
1. ``ROTA_VERSION`` env var (set by Streamlit Cloud / Vercel during deploy
   if you wire it up — recommended for production).
2. ``git rev-parse --short HEAD`` if the repo is reachable.
3. The literal string ``"dev"``.

The result is cached for the lifetime of the process; safe to call from
hot paths.
"""

from __future__ import annotations

import os
import subprocess
from functools import cache
from pathlib import Path


@cache
def get_app_version() -> str:
    env = os.environ.get("ROTA_VERSION", "").strip()
    if env:
        return env
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=Path(__file__).resolve().parents[2],
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        return out.decode().strip() or "dev"
    except (subprocess.SubprocessError, FileNotFoundError, OSError):
        return "dev"
