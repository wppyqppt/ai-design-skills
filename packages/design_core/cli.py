"""Unified `ads` CLI entrypoint for ai-design-skills."""

from __future__ import annotations

import subprocess
import sys
from typing import Dict, List

from .paths import REPO_ROOT, SCRIPTS_DIR

SCRIPT_COMMANDS: Dict[str, str] = {
    "ingest": "ingest_assets.py",
    "query": "query_assets.py",
    "brand": "generate_brand.py",
    "audit": "render_and_audit.py",
    "pptx": "export_pptx.py",
    "motion": "render_motion.py",
    "voice": "build_voice_package.py",
    "srt": "sync_timeline_srt.py",
    "test": "self_test.py",
}

HELP_TEXT = """\
ads — Asset-Driven Designer Unified CLI (ai-design-skills v2.0.0)

Usage:
  ads <command> [options...]

Commands:
  ingest      Incrementally scan local/GitHub/video assets into SQLite + FTS5
  query       Multi-dimensional asset retrieval (FTS5 + CIE Lab ΔE + safe zones + Iconify)
  brand       Synthesize WCAG-verified 96-var Brand Design Tokens (--hex / --from-image)
  audit       Playwright DOM + pixel audit, --auto-fix self-healing & @2x PNG/PDF/PPTX export
  pptx        Export HTML/CSS designs or multi-slide decks into natively editable .pptx
  motion      Deterministic code-motion renderer, Contact Sheet & -16dB SFX MP4/GIF export
  voice       Synthesize voiceover MP3 + exact SRT + TIMELINE_SPEC from plain text
  srt         Align existing .srt/.vtt/.json transcript into TIMELINE_SPEC + SFX cue sheet
  templates   List declarative master templates from templates/manifest.json
  build-docs  Sync templates, manifest, brands & shared JS audit engine into docs/ (SSOT)
  studio      Launch local dual-mode Visual Web Studio (http://127.0.0.1:8765)
  mcp         Start FastMCP stdio server for Claude Code / Cursor / Antigravity
  test        Run full-pipeline automated regression test suite (self_test.py)

Examples:
  ads templates --category static
  ads build-docs
  ads query --query "tech hero" --type bg --ratio 16:9 --prefer-zone left-column
  ads brand --hex "#0D9488" --mode dark --name emerald_saas
  ads audit ./poster.html --size 1920x1080 --scale 2 --auto-fix --export png,pdf
  ads pptx ./slide_deck_master.html --brand editorial_minimal --out ./deck.pptx
  ads motion ./showreel.html --srt ./voice.srt --audio ./voice.mp3 --mix-sfx --export mp4
  ads mcp
"""


def main(argv: List[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(HELP_TEXT)
        return 0

    subcmd = args[0].lower()
    rest = args[1:]

    if subcmd == "mcp":
        from .mcp_server import main as mcp_main

        return mcp_main()

    if subcmd == "templates":
        if any(flag in rest for flag in ("--query", "-q", "--ratio", "-r", "--has-media", "--is-motion", "--top-k", "-k", "--include-remote")):
            script_path = SCRIPTS_DIR / "query_templates.py"
            return subprocess.call([sys.executable, str(script_path), *rest])
        import json
        from .registry import list_templates

        cat = None
        if "--category" in rest:
            idx = rest.index("--category")
            if idx + 1 < len(rest):
                cat = rest[idx + 1]
        print(json.dumps({"templates": list_templates(category=cat)}, ensure_ascii=False, indent=2))
        return 0

    if subcmd == "build-docs":
        import json
        from .registry import sync_docs_bundle

        print(json.dumps(sync_docs_bundle(), ensure_ascii=False, indent=2))
        return 0

    if subcmd == "studio":
        server_py = REPO_ROOT / "web_studio" / "server.py"
        if not server_py.exists():
            print(f"Error: Web Studio server not found at {server_py}", file=sys.stderr)
            return 1
        return subprocess.call([sys.executable, str(server_py), *rest])

    if subcmd in SCRIPT_COMMANDS:
        script_path = SCRIPTS_DIR / SCRIPT_COMMANDS[subcmd]
        if not script_path.exists():
            print(f"Error: Script not found at {script_path}", file=sys.stderr)
            return 1
        return subprocess.call([sys.executable, str(script_path), *rest])

    print(f"Unknown command: '{subcmd}'. Run `ads --help` for available commands.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
