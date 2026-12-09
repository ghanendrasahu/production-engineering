"""Offline, agent-neutral CLI for the production-engineering skill.

The package deliberately has no third-party dependencies. It reads the
generated catalog and the skill Markdown directly, so it works in a fresh
checkout with no network access.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL_MD = REPO / ".agents" / "skills" / "production-engineering" / "SKILL.md"


def _read_version() -> str:
    try:
        text = SKILL_MD.read_text(encoding="utf-8")
    except OSError:
        return "0.0.0"
    match = re.search(r"\*\*Version:\*\*\s+(\d+\.\d+\.\d+)", text)
    return match.group(1) if match else "0.0.0"


__version__ = _read_version()

__all__ = ["__version__"]
