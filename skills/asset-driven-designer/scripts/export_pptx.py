#!/usr/bin/env python3
"""
Asset-Driven Designer — M11 CLI Shim: HTML/CSS to Natively Editable PowerPoint (.pptx) Exporter.

Core implementation lives in `packages/design_core/exporters/pptx.py`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
REPO_PACKAGES = SKILL_ROOT.parent.parent / "packages"
if REPO_PACKAGES.exists() and str(REPO_PACKAGES) not in sys.path:
    sys.path.insert(0, str(REPO_PACKAGES))

from design_core.exporters.pptx import export_html_to_pptx  # noqa: E402,F401
from design_core.tokens import parse_size  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export HTML/CSS design or multi-slide deck into a natively editable PowerPoint (.pptx) file."
    )
    parser.add_argument("input", type=Path, help="Path to HTML design/slide-deck file")
    parser.add_argument("--out", type=Path, default=None, help="Output .pptx path (default: <input_dir>/exports/<stem>.pptx)")
    parser.add_argument("--size", type=str, default="1920x1080", help="Logical viewport WxH (default: 1920x1080)")
    parser.add_argument("--brand", type=str, default=None, help="Optional brand preset name or JSON path")
    parser.add_argument("--query-string", type=str, default=None, help="Optional URL query string")
    parser.add_argument("--single-slide", action="store_true", help="Export only the single active viewport")
    parser.add_argument("--timeout-ms", type=int, default=15000, help="Navigation timeout in ms")
    args = parser.parse_args()

    if not args.input.expanduser().exists():
        print(json.dumps({"status": "ERROR", "message": f"Input file not found: {args.input}"}, ensure_ascii=False), file=sys.stderr)
        return 1

    w, h = parse_size(args.size)
    out_path = args.out if args.out else args.input.expanduser().resolve().parent / "exports" / f"{args.input.stem}.pptx"
    res = export_html_to_pptx(
        input_path=args.input,
        output_path=out_path,
        width=w,
        height=h,
        brand=args.brand,
        query_string=args.query_string,
        all_slides=not args.single_slide,
        timeout_ms=args.timeout_ms,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
