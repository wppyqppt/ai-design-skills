#!/usr/bin/env python3
"""
Asset-Driven Designer — M04: 98-Variable Brand Design Token Generator (`generate_brand.py`).

Implements Refactoring UI color science:
  - 9-shade Primary Brand Ramp (100..900) with hue rotation (<= 22 deg toward perceptual
    brightness peaks 60/180/300 when lightening, or 0/120/240 when darkening) + non-linear
    saturation preservation so light/dark stops never turn muddy.
  - 11-shade Tinted Neutral Ramp (50..950) carrying brand color temperature.
  - Automatic WCAG AA contrast tuning (>= 4.5:1 normal text, >= 3.0:1 large display) across
    all foreground/background pairings.
  - Emits exact 98-variable `brands/<name>.json` schema + standalone `preview_<name>.html`.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SKILL_ROOT = Path(__file__).resolve().parent.parent
BRANDS_DIR = SKILL_ROOT / "brands"
REPO_PACKAGES = SKILL_ROOT.parent.parent / "packages"
if REPO_PACKAGES.exists() and str(REPO_PACKAGES) not in sys.path:
    sys.path.insert(0, str(REPO_PACKAGES))

from design_core import color as _core_color  # noqa: E402
from design_core import tokens as _core_tokens  # noqa: E402
from design_core.tokens import (  # noqa: E402,F401
    VALID_BRAND_STYLES,
    VALID_FONT_STYLES,
    VALID_NEUTRAL_TEMPS,
    VALID_NEUTRAL_TINTS,
    build_neutral_ramp,
    build_primary_ramp,
    resolve_neutral_tint,
    synthesize_brand_tokens,
)


# ---------------------------------------------------------------------------
# Color Math & WCAG Contrast Helpers (re-exported from design_core.color)
# ---------------------------------------------------------------------------
hex_to_rgb = _core_color.parse_hex
rgb_to_hex = _core_color.rgb_to_hex
hex_to_hsl = _core_color.hex_to_hsl
hsl_to_hex = _core_color.hsl_to_hex
rgba_str = _core_color.rgba_str
contrast_ratio = _core_color.hex_contrast_ratio
ensure_wcag_contrast = _core_color.ensure_wcag_contrast
rotate_hue_toward = _core_color.rotate_hue_toward


def rel_luminance(hx: str) -> float:
    return _core_color.rel_luminance(hex_to_rgb(hx))


def extract_anchor_from_image(image_path: Path) -> Tuple[str, str, Dict[str, Any]]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from ingest_assets import analyze_raster_bytes  # noqa: E402

    features = analyze_raster_bytes(image_path.read_bytes())
    doms: List[str] = features.get("dominant_hex_list", ["#0EA5E9"])
    bri = float(features.get("brightness_score", 50.0))

    # Pick the most saturated dominant color as primary anchor
    best_hex = doms[0]
    best_sat = -1.0
    for hx in doms:
        _, s, l = hex_to_hsl(hx)
        if 12.0 <= l <= 88.0 and s > best_sat:
            best_sat = s
            best_hex = hx

    inferred_mode = "light" if bri >= 58.0 else "dark"
    return best_hex, inferred_mode, {"dominant_hex_list": doms, "brightness_score": bri}


def render_preview_html(brand_json: Dict[str, Any], wcag_report: List[Dict[str, Any]]) -> str:
    vars_dict = brand_json["css_variables"]
    meta = brand_json["meta"]
    css_lines = "\n".join(f"      {k}: {v};" for k, v in vars_dict.items())

    neutral_tiles = "".join(
        f'<div class="tile"><div class="sw" style="background:{v}"></div><div class="meta"><b>{k.replace("--","")}</b><span>{v}</span></div></div>'
        for k, v in vars_dict.items() if k.startswith("--neutral-")
    )
    primary_tiles = "".join(
        f'<div class="tile"><div class="sw" style="background:{v}"></div><div class="meta"><b>{k.replace("--","")}</b><span>{v}</span></div></div>'
        for k, v in vars_dict.items() if k.startswith("--primary-")
    )
    wcag_rows = "".join(
        f'<tr><td>{w["pair"]}</td><td><code>{w["fg"]}</code></td><td><code>{w["bg"]}</code></td><td><b>{w["ratio"]}:1</b></td><td class="ok">{"PASS" if w["pass"] else "FAIL"}</td></tr>'
        for w in wcag_report
    )
    elev_cards = "".join(
        f'<div class="elev" style="box-shadow:var(--elevation-{i});">--elevation-{i}</div>'
        for i in range(1, 6)
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <title>Brand Preview — {meta['name']}</title>
  <style>
    :root {{
{css_lines}
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg-canvas);
      color: var(--text-primary);
      font-family: var(--font-sans);
      padding: 48px 64px;
      line-height: 1.5;
    }}
    .wrap {{ max-width: 1120px; margin: 0 auto; display: flex; flex-direction: column; gap: 32px; }}
    header {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 1px solid var(--border-subtle); padding-bottom: 20px; }}
    h1 {{ font-family: var(--font-display); font-size: var(--text-3xl); line-height: 1.15; }}
    .badge {{ padding: 6px 14px; border-radius: var(--radius-pill); background: var(--accent-soft); color: var(--accent-primary); font-family: var(--font-mono); font-size: 12px; font-weight: 600; }}
    .card {{ background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: var(--radius-lg); padding: 24px; box-shadow: var(--elevation-3); }}
    h2 {{ font-size: 15px; font-family: var(--font-mono); text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-muted); margin-bottom: 16px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(92px, 1fr)); gap: 10px; }}
    .tile {{ border-radius: var(--radius-sm); overflow: hidden; border: 1px solid var(--border-subtle); background: var(--bg-elevated); }}
    .sw {{ height: 48px; }}
    .meta {{ padding: 6px 8px; font-family: var(--font-mono); font-size: 11px; display: flex; flex-direction: column; gap: 2px; }}
    .meta span {{ color: var(--text-muted); font-size: 10px; }}
    .elev-row {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; }}
    .elev {{ background: var(--bg-surface); border-radius: var(--radius-md); padding: 22px 12px; text-align: center; font-family: var(--font-mono); font-size: 12px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--border-subtle); }}
    .ok {{ color: var(--accent-primary); font-family: var(--font-mono); font-weight: 700; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <span class="badge">{meta['id']} · {meta['mode'].upper()} · {meta.get('neutral_temperature', 'auto')} · tint={meta.get('neutral_tint', 'medium')} · {len(vars_dict)} VARS</span>
        <h1 style="margin-top:10px;">{meta['name']}</h1>
      </div>
      <div style="display:flex;gap:10px;align-items:center;">
        <div class="badge" style="background:var(--accent-primary);color:var(--text-on-accent);">Primary Accent</div>
        <div class="badge" style="background:var(--accent-secondary);color:var(--bg-canvas);">Secondary Accent</div>
      </div>
    </header>
    <section class="card"><h2>Neutral Tinted Ramp (50–950)</h2><div class="grid">{neutral_tiles}</div></section>
    <section class="card"><h2>Primary Brand Ramp (100–900)</h2><div class="grid">{primary_tiles}</div></section>
    <section class="card"><h2>5-Level Dual-Part Elevation</h2><div class="elev-row">{elev_cards}</div></section>
    <section class="card"><h2>WCAG AA Contrast Verification</h2><table><thead><tr><th>Pair</th><th>Foreground</th><th>Background</th><th>Ratio</th><th>Status</th></tr></thead><tbody>{wcag_rows}</tbody></table></section>
  </div>
</body>
</html>"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a 98-variable WCAG-verified Brand Design Token JSON and HTML preview from a Hex color or reference image."
    )
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--hex", dest="hex_color", type=str, help="Anchor primary Hex color (e.g. '#0D9488')")
    src_group.add_argument("--from-image", type=Path, help="Extract anchor color & mode from a reference image via K-Means")
    parser.add_argument("--mode", choices=["dark", "light"], default=None, help="Color mode (auto-inferred with --from-image; defaults to dark with --hex)")
    parser.add_argument(
        "--neutral-temp",
        choices=list(VALID_NEUTRAL_TEMPS),
        default="auto",
        help="Decoupled substrate neutral temperature: auto|warm|paper|cool|stone|graphite (default: auto)",
    )
    parser.add_argument(
        "--neutral-tint",
        choices=list(VALID_NEUTRAL_TINTS),
        default=None,
        help="Neutral tint strength: none|low|medium (auto-lowers to 'low' for high-sat green/yellow/orange in dark mode)",
    )
    parser.add_argument(
        "--accent-hex",
        dest="accent_hex",
        type=str,
        default=None,
        help="Optional contrasting secondary accent Hex color for dual-accent systems (e.g. moss green + '#FF5500' signal orange)",
    )
    parser.add_argument(
        "--font-style",
        dest="font_style",
        choices=list(VALID_FONT_STYLES),
        default="auto",
        help="Explicitly lock --font-display stack: auto|sans|serif|mono (prevents day/night font jumps & paper/brutalism conflicts)",
    )
    parser.add_argument(
        "--bg-hex",
        dest="bg_hex",
        type=str,
        default=None,
        help="Pin exact canvas background Hex color (e.g. '#F6F3EC') with harmonized surface/elevated derivation",
    )
    parser.add_argument(
        "--ink-hex",
        dest="ink_hex",
        type=str,
        default=None,
        help="Pin exact primary ink Hex color (e.g. '#222726') with automatic WCAG AA verification",
    )
    parser.add_argument(
        "--monochrome",
        action="store_true",
        help="Monochrome luxury mode: suppress clashing complementary accents and generate same-hue metallic/tonal scale",
    )
    parser.add_argument(
        "--style",
        choices=list(VALID_BRAND_STYLES),
        default="default",
        help="Visual surface style: default|neo-brutalism (pure-black heavy borders & zero-blur offset shadows 3px/5px/8px)",
    )
    parser.add_argument(
        "--palette-extra",
        dest="palette_extra",
        type=str,
        default=None,
        help="Optional comma-separated 1-4 extra hex colors (e.g. '#F59E0B,#10B981') to synthesize WCAG-verified --accent-3-* / --accent-4-* scales",
    )
    parser.add_argument("--name", required=True, type=str, help="Brand preset ID (e.g. 'emerald_saas')")
    parser.add_argument("--display-name", type=str, default=None, help="Human-friendly brand display title")
    parser.add_argument(
        "--out",
        "--out-dir",
        "-o",
        dest="out_path",
        type=Path,
        default=BRANDS_DIR,
        help="Output .json file path (writes directly) or output directory for <name>.json (default: brands/)",
    )
    parser.add_argument("--preview-out", type=Path, default=None, help="Optional path for preview_<name>.html (default: <out_dir>/preview_<name>.html)")
    parser.add_argument("--no-preview", action="store_true", help="Skip generating HTML swatch preview")
    args = parser.parse_args()

    image_meta: Optional[Dict[str, Any]] = None
    if args.from_image:
        img_path = args.from_image.expanduser().resolve()
        if not img_path.exists():
            print(json.dumps({"error": f"Image not found: {img_path}"}, ensure_ascii=False), file=sys.stderr)
            return 1
        anchor_hex, inferred_mode, image_meta = extract_anchor_from_image(img_path)
        mode = args.mode or inferred_mode
    else:
        anchor_hex = args.hex_color
        hex_to_rgb(anchor_hex)  # Validate early
        mode = args.mode or "dark"

    brand_json, wcag_report = synthesize_brand_tokens(
        name=args.name,
        base_hex=anchor_hex,
        mode=mode,
        display_name=args.display_name,
        neutral_temp=args.neutral_temp,
        neutral_tint=args.neutral_tint,
        accent_hex=args.accent_hex,
        font_style=args.font_style,
        bg_hex=args.bg_hex,
        ink_hex=args.ink_hex,
        monochrome=args.monochrome,
        style=args.style,
        palette_extra=args.palette_extra,
    )

    target_out = args.out_path.expanduser().resolve()
    safe_id = brand_json["meta"]["id"]
    if target_out.suffix.lower() == ".json":
        target_out.parent.mkdir(parents=True, exist_ok=True)
        json_path = target_out
        out_dir = target_out.parent
    else:
        out_dir = target_out
        out_dir.mkdir(parents=True, exist_ok=True)
        json_path = out_dir / f"{safe_id}.json"
    json_path.write_text(json.dumps(brand_json, ensure_ascii=False, indent=2), encoding="utf-8")

    preview_path: Optional[Path] = None
    if not args.no_preview:
        preview_path = args.preview_out.expanduser().resolve() if args.preview_out else (out_dir / f"preview_{safe_id}.html")
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        preview_path.write_text(render_preview_html(brand_json, wcag_report), encoding="utf-8")

    all_pass = all(w["pass"] for w in wcag_report)
    summary = {
        "status": "PASS" if all_pass else "WARN",
        "brand_id": safe_id,
        "mode": mode,
        "anchor_hex": anchor_hex.upper(),
        "accent_hex": args.accent_hex.upper() if args.accent_hex else None,
        "neutral_temp": brand_json["meta"]["neutral_temperature"],
        "neutral_tint": brand_json["meta"]["neutral_tint"],
        "font_style": brand_json["meta"]["font_style"],
        "style": brand_json["meta"]["style"],
        "monochrome": brand_json["meta"]["monochrome"],
        "pinned_bg_hex": brand_json["meta"]["pinned_bg_hex"],
        "pinned_ink_hex": brand_json["meta"]["pinned_ink_hex"],
        "palette_extra_hexes": brand_json["meta"]["palette_extra_hexes"],
        "low_saturation_protected": brand_json["meta"]["low_saturation_protected"],
        "css_variable_count": len(brand_json["css_variables"]),
        "json_path": str(json_path),
        "preview_path": str(preview_path) if preview_path else None,
        "image_extraction": image_meta,
        "wcag_checks": wcag_report,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
