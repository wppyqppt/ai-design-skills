#!/usr/bin/env python3
"""
Asset-Driven Designer — Declarative Atomic Block Assembler (P05).

Accepts a structured JSON deck specification:
  {
    "title": "...",
    "ratio": "16:9" | "3:4" | "9:16" | "1:1",
    "brand": "default_tech" | "editorial_minimal" | "vibrant_campaign" | "/path/to/brand.json",
    "meta_left": "...",
    "meta_right": "...",
    "blocks": [
      { "type": "cover_hero", "slots": { ... } },
      { "type": "content_bento_3col", "slots": { ... } }
    ]
  }
and compiles it into a zero-dependency single-file multi-slide HTML compatible with:
  - `?slide=1..N`
  - `render_and_audit.py --all-slides --strict`
  - `export_pptx.py` (natively editable PowerPoint export)
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
BRANDS_DIR = SKILL_ROOT / "brands"
SRC_ROOT = SKILL_ROOT / "templates_src"
BASE_DIR = SRC_ROOT / "_base"
BLOCKS_DIR = SRC_ROOT / "blocks"
ASSETS_DIR = SKILL_ROOT / "assets" / "library"

RATIO_DIMS: Dict[str, Tuple[int, int, str]] = {
    "16:9": (1920, 1080, "deck-landscape"),
    "ph": (1270, 760, "deck-landscape"),
    "4:3": (1600, 1200, "deck-landscape"),
    "3:4": (1200, 1600, "deck-portrait"),
    "4:5": (1200, 1500, "deck-portrait"),
    "9:16": (1080, 1920, "deck-portrait"),
    "1:1": (1200, 1200, "deck-portrait"),
}

SVG_ICONS = [
    '<path d="M12 3l1.9 5.8a2 2 0 0 0 1.3 1.3L21 12l-5.8 1.9a2 2 0 0 0-1.3 1.3L12 21l-1.9-5.8a2 2 0 0 0-1.3-1.3L3 12l5.8-1.9a2 2 0 0 0 1.3-1.3Z"/>',
    '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/>',
]


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def _resolve_brand_css(brand_name: Optional[str]) -> str:
    if not brand_name:
        return ""
    cand = Path(brand_name).expanduser()
    if not cand.exists():
        fname = brand_name if brand_name.endswith(".json") else f"{brand_name}.json"
        cand = BRANDS_DIR / fname
    if not cand.exists():
        raise FileNotFoundError(f"Brand token file not found: {brand_name}")
    data = json.loads(cand.read_text(encoding="utf-8"))
    css_vars = data.get("css_variables", {})
    lines = [f"  {k}: {v};" for k, v in css_vars.items() if str(k).startswith("--")]
    return ":root {\n" + "\n".join(lines) + "\n}"


def _resolve_asset_src(raw_src: str, out_path: Optional[Path], web_asset_prefix: Optional[str] = None) -> str:
    if not raw_src:
        if web_asset_prefix:
            return f"{web_asset_prefix.rstrip('/')}/bg/tech_neural_dark_hero.png"
        default_img = ASSETS_DIR / "bg" / "tech_neural_dark_hero.png"
        raw_src = str(default_img.resolve())
    if raw_src.startswith(("http://", "https://", "data:", "file://", "/", "./", "../")):
        return raw_src
    if web_asset_prefix:
        clean = raw_src.lstrip("/")
        if clean.startswith("assets/library/"):
            clean = clean[len("assets/library/"):]
        return f"{web_asset_prefix.rstrip('/')}/{clean}"
    p = Path(raw_src).expanduser()
    if not p.is_absolute():
        # Try relative to SKILL_ROOT/assets/library, then SKILL_ROOT
        c1 = (ASSETS_DIR / raw_src).resolve()
        c2 = (SKILL_ROOT / raw_src).resolve()
        p = c1 if c1.exists() else c2
    if p.exists():
        if out_path is not None:
            try:
                return os.path.relpath(p.resolve(), out_path.resolve().parent)
            except ValueError:
                return p.resolve().as_uri()
        return p.resolve().as_uri()
    return raw_src


def _render_block_html(
    block: Dict[str, Any],
    slide_num: int,
    total_slides: int,
    deck_meta_left: str,
    deck_meta_right: str,
    out_path: Optional[Path],
    web_asset_prefix: Optional[str] = None,
) -> str:
    btype = str(block.get("type", "")).strip()
    tpl_file = BLOCKS_DIR / f"{btype}.html"
    if not tpl_file.exists():
        raise ValueError(f"Unknown block type '{btype}'. Available blocks in {BLOCKS_DIR}.")

    slots: Dict[str, Any] = dict(block.get("slots") or {})
    page_label = f"{slide_num:02d} / {total_slides:02d}"

    ctx: Dict[str, str] = {
        "slide_num": str(slide_num),
        "page_label": _esc(page_label),
        "eyebrow": _esc(slots.get("eyebrow", f"SECTION {slide_num:02d}")),
        "headline": _esc(slots.get("headline", "")),
        "subheadline": _esc(slots.get("subheadline", "")),
        "cta": _esc(slots.get("cta", "立即开始 →")),
        "url": _esc(slots.get("url", "github.com/ai-design-skills")),
        "summary": _esc(slots.get("summary", "")),
        "quote": _esc(slots.get("quote", "")),
        "context": _esc(slots.get("context", "")),
        "author": _esc(slots.get("author", "")),
        "customer": _esc(slots.get("customer", "")),
        "role": _esc(slots.get("role", "")),
        "takeaway": _esc(slots.get("takeaway", "")),
        "left_tag": _esc(slots.get("left_tag", "BEFORE")),
        "left_title": _esc(slots.get("left_title", "传统方案")),
        "right_tag": _esc(slots.get("right_tag", "AFTER")),
        "right_title": _esc(slots.get("right_title", "新一代引擎")),
        "meta_left": _esc(slots.get("meta_left", deck_meta_left)),
        "meta_right": _esc(slots.get("meta_right", deck_meta_right)),
        "hero_image": _esc(_resolve_asset_src(str(slots.get("hero_image", "")), out_path, web_asset_prefix=web_asset_prefix)),
    }

    # Structured collection builders
    if "pills" in slots or btype == "cover_swiss":
        pills = slots.get("pills") or ["DESIGN TOKENS", "OFFLINE READY", "WCAG AA"]
        ctx["pills_html"] = "".join(f'<span class="swiss-meta-pill">{_esc(p)}</span>' for p in pills)

    if btype == "content_bento_3col":
        items = slots.get("items") or []
        cards = []
        for idx, it in enumerate(items[:3]):
            svg_p = SVG_ICONS[idx % len(SVG_ICONS)]
            feat_cls = " ads-card-featured" if it.get("featured") else ""
            cards.append(
                f'<article class="ads-card{feat_cls}">'
                f'<div class="ads-icon-badge" aria-hidden="true">'
                f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">{svg_p}</svg>'
                f'</div>'
                f'<h3 class="bento-item-title">{_esc(it.get("title", ""))}</h3>'
                f'<p class="bento-item-desc">{_esc(it.get("desc", ""))}</p>'
                f'<div class="bento-item-meta">{_esc(it.get("meta", ""))}</div>'
                f"</article>"
            )
        ctx["items_html"] = "".join(cards)

    if btype == "content_comparison":
        l_items = slots.get("left_items") or []
        r_items = slots.get("right_items") or []
        ctx["left_items_html"] = "".join(
            f'<li><span class="bullet-dot"></span><span>{_esc(x)}</span></li>' for x in l_items
        )
        ctx["right_items_html"] = "".join(
            f'<li><span class="bullet-dot"></span><span>{_esc(x)}</span></li>' for x in r_items
        )

    if btype == "content_media_split":
        bullets = slots.get("bullets") or []
        ctx["bullets_html"] = "".join(
            f'<li><span class="bullet-dot"></span><span>{_esc(x)}</span></li>' for x in bullets
        )

    if btype == "content_checklist":
        steps = slots.get("steps") or []
        parts = []
        for idx, st in enumerate(steps[:4], start=1):
            num = str(st.get("num") or f"{idx:02d}")
            parts.append(
                f'<article class="step-card">'
                f'<div class="step-num">{_esc(num)}</div>'
                f'<div style="display:flex;flex-direction:column;gap:6px;">'
                f'<h3 style="font-family:var(--font-display);font-size:var(--text-xl);font-weight:700;color:var(--text-primary);line-height:1.25;">{_esc(st.get("title", ""))}</h3>'
                f'<p style="font-size:var(--text-base);color:var(--text-secondary);line-height:1.5;">{_esc(st.get("desc", ""))}</p>'
                f"</div></article>"
            )
        ctx["steps_html"] = "".join(parts)

    if btype == "data_kpi_hero":
        metrics = slots.get("metrics") or []
        parts = []
        for m in metrics[:3]:
            parts.append(
                f'<article class="ads-kpi-card">'
                f'<span class="ads-kpi-delta">{_esc(m.get("delta", ""))}</span>'
                f'<div class="ads-kpi-value">{_esc(m.get("value", ""))}</div>'
                f'<div class="ads-kpi-label">{_esc(m.get("label", ""))}</div>'
                f"</article>"
            )
        ctx["metrics_html"] = "".join(parts)

    if btype == "data_bar_chart":
        bars = slots.get("bars") or []
        parts = []
        for b in bars[:5]:
            pct = max(8, min(100, int(b.get("pct", 50))))
            parts.append(
                f'<div class="bar-row">'
                f'<div class="bar-meta"><span class="bar-label">{_esc(b.get("label", ""))}</span>'
                f'<span class="bar-val">{_esc(b.get("value", f"{pct}%"))}</span></div>'
                f'<div class="bar-track"><div class="bar-fill" style="width:{pct}%;"></div></div>'
                f"</div>"
            )
        ctx["bars_html"] = "".join(parts)

    if btype == "data_funnel":
        stages = slots.get("stages") or []
        parts = []
        for idx, st in enumerate(stages[:4]):
            w_pct = max(46, min(100, int(st.get("width_pct", 100 - idx * 14))))
            top_cls = " top" if idx == 0 else ""
            parts.append(
                f'<div class="funnel-stage{top_cls}" style="width:{w_pct}%;">'
                f'<div style="display:flex;flex-direction:column;gap:4px;">'
                f'<span style="font-family:var(--font-mono);font-size:var(--text-xs);color:var(--accent-primary);font-weight:700;">STAGE 0{idx + 1}</span>'
                f'<strong style="font-size:var(--text-xl);color:var(--text-primary);">{_esc(st.get("label", ""))}</strong>'
                f"</div>"
                f'<div style="text-align:right;">'
                f'<div style="font-family:var(--font-mono);font-size:var(--text-2xl);font-weight:700;color:var(--text-primary);">{_esc(st.get("value", ""))}</div>'
                f'<div style="font-family:var(--font-mono);font-size:var(--text-xs);color:var(--text-muted);">{_esc(st.get("rate", ""))}</div>'
                f"</div></div>"
            )
        ctx["stages_html"] = "".join(parts)

    if btype == "data_architecture":
        lanes = slots.get("lanes") or []
        arrow_svg = (
            '<div class="arch-arrow" aria-hidden="true">'
            '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2">'
            '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/></svg></div>'
        )
        parts = []
        for idx, lane in enumerate(lanes[:3]):
            if idx > 0:
                parts.append(arrow_svg)
            feat = " ads-card-featured" if idx == 1 else ""
            nodes_html = "".join(
                f'<div class="arch-node-pill">{_esc(n)}</div>' for n in (lane.get("nodes") or [])
            )
            parts.append(
                f'<article class="ads-card{feat}">'
                f'<span class="ads-eyebrow">{_esc(lane.get("tag", f"LAYER 0{idx + 1}"))}</span>'
                f'<h3 class="bento-item-title">{_esc(lane.get("title", ""))}</h3>'
                f'<div style="display:flex;flex-direction:column;gap:10px;margin-top:6px;">{nodes_html}</div>'
                f"</article>"
            )
        ctx["lanes_html"] = "".join(parts)

    if btype == "story_timeline":
        milestones = slots.get("milestones") or []
        parts = []
        for ms in milestones[:4]:
            feat = " ads-card-featured" if ms.get("active") else ""
            parts.append(
                f'<article class="ads-card{feat}">'
                f'<span class="compare-tag">{_esc(ms.get("phase", ""))}</span>'
                f'<h3 style="font-family:var(--font-display);font-size:var(--text-xl);font-weight:700;color:var(--text-primary);line-height:1.25;">{_esc(ms.get("title", ""))}</h3>'
                f'<p style="font-size:var(--text-sm);color:var(--text-secondary);line-height:1.5;">{_esc(ms.get("desc", ""))}</p>'
                f"</article>"
            )
        ctx["milestones_html"] = "".join(parts)

    if btype == "story_testimonial":
        impacts = slots.get("impacts") or []
        parts = []
        for imp in impacts[:2]:
            parts.append(
                f'<article class="ads-kpi-card" style="flex:1;">'
                f'<span class="ads-kpi-delta">{_esc(imp.get("tag", "IMPACT"))}</span>'
                f'<div class="ads-kpi-value" style="font-size:var(--text-4xl);">{_esc(imp.get("value", ""))}</div>'
                f'<div class="ads-kpi-label">{_esc(imp.get("label", ""))}</div>'
                f"</article>"
            )
        ctx["impacts_html"] = "".join(parts)

    if btype == "story_pricing":
        tiers = slots.get("tiers") or []
        parts = []
        for t in tiers[:3]:
            feat = " ads-card-featured" if t.get("featured") else ""
            feats_html = "".join(
                f'<li><span class="bullet-dot"></span><span>{_esc(f)}</span></li>' for f in (t.get("features") or [])[:4]
            )
            badge = f'<span class="compare-tag">{_esc(t.get("badge", ""))}</span>' if t.get("badge") else ""
            parts.append(
                f'<article class="ads-card{feat}">'
                f'{badge}'
                f'<h3 class="bento-item-title">{_esc(t.get("name", ""))}</h3>'
                f'<div class="price-big">{_esc(t.get("price", ""))}</div>'
                f'<ul class="bullet-list" style="margin-top:8px;">{feats_html}</ul>'
                f"</article>"
            )
        ctx["tiers_html"] = "".join(parts)

    raw = tpl_file.read_text(encoding="utf-8")
    return re.sub(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", lambda m: ctx.get(m.group(1), ""), raw)


def assemble_deck(
    spec: Dict[str, Any],
    out_path: Optional[Path] = None,
    return_html: bool = False,
    web_asset_prefix: Optional[str] = None,
) -> Dict[str, Any]:
    title = str(spec.get("title") or "Assembled Design Deck")
    ratio = str(spec.get("ratio") or "16:9")
    brand = spec.get("brand") or "default_tech"
    blocks = list(spec.get("blocks") or [])
    if not blocks:
        raise ValueError("Deck spec must include at least one block in `blocks`.")

    width, height, orient_cls = RATIO_DIMS.get(ratio, (1920, 1080, "deck-landscape"))
    meta_left = str(spec.get("meta_left") or title.upper())
    meta_right = str(spec.get("meta_right") or f"{brand.upper()} · {ratio}")

    tokens_css = (BASE_DIR / "tokens_fallback.css").read_text(encoding="utf-8")
    brand_override_css = _resolve_brand_css(brand)
    reset_css = (BASE_DIR / "layout_reset.css").read_text(encoding="utf-8")
    blocks_css = (BLOCKS_DIR / "blocks_styles.css").read_text(encoding="utf-8")
    bridge_js = (BASE_DIR / "brand_bridge.js").read_text(encoding="utf-8")

    rendered_slides: List[str] = []
    for idx, blk in enumerate(blocks, start=1):
        rendered_slides.append(
            _render_block_html(
                block=blk,
                slide_num=idx,
                total_slides=len(blocks),
                deck_meta_left=meta_left,
                deck_meta_right=meta_right,
                out_path=out_path,
                web_asset_prefix=web_asset_prefix,
            )
        )

    ads_meta = json.dumps(
        {
            "id": re.sub(r"[^a-z0-9_]+", "_", title.lower()).strip("_") or "assembled_deck",
            "title": title,
            "category": "slide_deck" if ratio == "16:9" else "social",
            "default_width": width,
            "default_height": height,
            "ratio_label": ratio,
            "supports_slides": len(blocks) > 1,
            "slide_count": len(blocks),
        },
        ensure_ascii=False,
    )

    doc_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="ads-template" content='{html.escape(ads_meta, quote=True)}' />
  <title>{_esc(title)}</title>
  <style>
{tokens_css}
{brand_override_css}
{reset_css}
{blocks_css}
  </style>
</head>
<body class="{orient_cls}">
{"".join(rendered_slides)}
  <script>
{bridge_js}
  </script>
</body>
</html>
"""
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(doc_html, encoding="utf-8")

    result: Dict[str, Any] = {
        "status": "PASS",
        "title": title,
        "ratio": ratio,
        "size": f"{width}x{height}",
        "brand": brand,
        "slide_count": len(blocks),
        "block_types": [b.get("type") for b in blocks],
        "output_path": str(out_path.resolve()) if out_path else None,
        "html_bytes": len(doc_html.encode("utf-8")),
    }
    if return_html:
        result["html"] = doc_html
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Assemble a multi-slide HTML deck or social carousel from declarative atomic blocks JSON."
    )
    parser.add_argument("spec_json", nargs="?", type=Path, help="Path to deck JSON specification")
    parser.add_argument("--out", "-o", type=Path, default=None, help="Output standalone HTML file path")
    parser.add_argument("--brand", type=str, default=None, help="Override brand token preset from JSON spec")
    parser.add_argument("--ratio", type=str, default=None, help="Override ratio (16:9, 3:4, 9:16, 1:1)")
    parser.add_argument("--list-blocks", action="store_true", help="List all 16 atomic block types and slot schemas")
    parser.add_argument("--compact", action="store_true", help="Compact single-line JSON output")
    args = parser.parse_args()

    if args.list_blocks:
        manifest = json.loads((BLOCKS_DIR / "blocks_manifest.json").read_text(encoding="utf-8"))
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0

    if not args.spec_json or not args.spec_json.exists():
        print("Error: Provide a valid deck spec JSON path (or pass --list-blocks).", file=sys.stderr)
        return 1

    spec = json.loads(args.spec_json.read_text(encoding="utf-8"))
    if args.brand:
        spec["brand"] = args.brand
    if args.ratio:
        spec["ratio"] = args.ratio

    out_path = args.out or args.spec_json.with_suffix(".html")
    res = assemble_deck(spec, out_path=out_path)
    if args.compact:
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
