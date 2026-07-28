#!/usr/bin/env python3
"""Compatibility entrypoint for the v0.3 installable CLI."""

from __future__ import annotations

import sys
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SOURCE_ROOT = REPOSITORY_ROOT / "src"
if str(SOURCE_ROOT) not in sys.path:
    sys.path.insert(0, str(SOURCE_ROOT))

from agent_cockpit.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
