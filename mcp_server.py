#!/usr/bin/env python3
"""Root entrypoint for launching the `ai-design-skills` FastMCP stdio server."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "packages"))

from design_core.mcp_server import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
