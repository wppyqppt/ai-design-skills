#!/usr/bin/env python3
"""
Asset-Driven Designer — Stage 3 CLI Shim: Automated Rendering, DOM/Pixel Audit,
Multi-Round Auto-Fix & Multi-Format Export (PNG / Vector PDF / Editable PPTX).

Core implementation lives in `packages/design_core/audit/runner.py`.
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

from design_core.audit.pixel import run_pixel_level_audit  # noqa: E402,F401
from design_core.audit.runner import (  # noqa: E402,F401
    HEALABLE_WARNING_CODES,
    audit_and_render,
    audit_and_render_single,
)
from design_core.js import load_js  # noqa: E402
from design_core.tokens import (  # noqa: E402,F401
    MULTI_SIZE_PRESETS,
    load_brand_tokens,
    parse_size,
)

# Back-compat exported constants for any external callers importing directly from this script
AUDIT_JS = load_js("audit.js")
AUTO_FIX_JS = load_js("autofix.js")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render HTML/SVG designs via Playwright, execute DOM + pixel audit, optional Auto-Fix, and export @2x PNG / PDF / PPTX."
    )
    parser.add_argument("input", type=Path, help="Path to HTML or SVG design file")
    parser.add_argument("--size", type=str, default="1920x1080", help="Target viewport WxH (default: 1920x1080)")
    parser.add_argument("--scale", "--dpr", dest="scale", type=float, default=2.0, help="Device scale factor for HiDPI export (default: 2.0)")
    parser.add_argument("--brand", type=str, default=None, help="Optional brand token preset name or JSON file path")
    parser.add_argument("--query-string", type=str, default=None, help="Optional URL query string (e.g. 'slide=1')")
    parser.add_argument("--export", type=str, default=None, help="Export formats comma-separated: png, pdf, pptx, or png,pdf,pptx")
    parser.add_argument("--auto-export", action="store_true", help="Automatically export PNG if audit passes with 0 errors")
    parser.add_argument("--multi-size", nargs="?", const="16:9,9:16,3:4", default=None, help="Batch render multi-size extension set (default: 16:9,9:16,3:4)")
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory for exported files (default: <input_dir>/exports)")
    parser.add_argument("--prefix", type=str, default=None, help="Filename prefix for exports")
    parser.add_argument("--safe-margin-pct", type=float, default=6.0, help="Short-edge safe margin percentage (default: 6.0)")
    parser.add_argument("--all-slides", action="store_true", help="Auto-detect .slide-page[data-slide], .carousel-slide[data-slide], or [data-slide] elements and audit/export every slide individually")
    parser.add_argument("--full-page", action="store_true", help="Capture full scrollable page for PNG export (auto-switches --layout-mode to 'web' unless explicitly set)")
    parser.add_argument(
        "--layout-mode",
        choices=["poster", "web"],
        default=None,
        help="Layout audit mode: 'poster' (enforce 6%% safe margin) or 'web' (disable fold safe-margin checks; default 'web' with --full-page, else 'poster')",
    )
    parser.add_argument(
        "--click-selectors",
        type=str,
        default=None,
        help="Comma-separated CSS selectors to click sequentially after initial pass (e.g. '#cartBtn,.risk-drawer-btn') and re-audit opened drawers/modals for contrast & overlap",
    )
    parser.add_argument("--timeout-ms", type=int, default=15000, help="Navigation timeout in ms")
    parser.add_argument("--report-out", type=Path, default=None, help="Optional path to save audit JSON report")
    parser.add_argument("--auto-fix", action="store_true", help="Enable M10 multi-round self-healing Auto-Fix loop")
    parser.add_argument("--max-fix-rounds", type=int, default=3, help="Max Auto-Fix iterations per view (default: 3)")
    parser.add_argument("--fixed-html-out", type=Path, default=None, help="Optional path to save self-healed HTML when --auto-fix is enabled")
    parser.add_argument("--strict", action="store_true", help="Exit with code 2 if any audit run has errors")
    parser.add_argument("--fail-on-warn", action="store_true", help="With --strict, also exit with code 2 if any warnings exist")
    args = parser.parse_args()

    input_path = args.input.expanduser().resolve()
    if not input_path.exists():
        print(json.dumps({"status": "ERROR", "message": f"Input file not found: {input_path}"}, ensure_ascii=False), file=sys.stderr)
        return 1

    final_output = audit_and_render(
        input_path=input_path,
        size=args.size,
        scale=args.scale,
        brand=args.brand,
        query_string=args.query_string,
        export_formats=args.export,
        auto_export=args.auto_export,
        multi_size=args.multi_size,
        out_dir=args.out_dir,
        prefix=args.prefix,
        safe_margin_pct=args.safe_margin_pct,
        all_slides=args.all_slides,
        full_page=args.full_page,
        timeout_ms=args.timeout_ms,
        auto_fix=args.auto_fix,
        max_fix_rounds=args.max_fix_rounds,
        fixed_html_out=args.fixed_html_out,
        use_pool=False,
        layout_mode=args.layout_mode,
        click_selectors=args.click_selectors,
    )

    if args.report_out:
        args.report_out.parent.mkdir(parents=True, exist_ok=True)
        args.report_out.write_text(json.dumps(final_output, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(final_output, ensure_ascii=False, indent=2))
    if args.strict and (final_output["total_errors"] > 0 or (args.fail_on_warn and final_output["total_warnings"] > 0)):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
