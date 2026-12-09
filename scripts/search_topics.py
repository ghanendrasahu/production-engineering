#!/usr/bin/env python3
"""Backward-compatible wrapper around ``python -m pe_cli search``.

The original interface is preserved for scripts and documentation written
against v2.0.0:

    python scripts/search_topics.py "rate limit"
    python scripts/search_topics.py --role sre --json
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from pe_cli.cli import main as cli_main  # noqa: E402


def main() -> int:
    return cli_main(["search", *sys.argv[1:]])


if __name__ == "__main__":
    sys.exit(main())
