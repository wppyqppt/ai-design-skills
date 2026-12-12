#!/usr/bin/env python3
"""
Asset-Driven Designer — Template Registry Builder & Docs Synchronizer (P03).

Scans `skills/asset-driven-designer/templates/*.html`, extracts `<meta name="ads-template">`
metadata + DOM `data-slot` contracts + slide/safe-zone/motion capabilities, generates:
  - `skills/asset-driven-designer/references/templates_registry.json`
  - `docs/templates_registry.json`
  - `skills/asset-driven-designer/templates/manifest.json` (kept 100% synced)
  - `docs/templates/manifest.json`
and copies all master HTML templates into `docs/templates/` (SSOT).
Optionally renders lightweight preview thumbnails into `docs/showcase/thumbs/<id>.png`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
REPO_ROOT = SKILL_ROOT.parent.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"
REFERENCES_DIR = SKILL_ROOT / "references"
DOCS_DIR = REPO_ROOT / "docs"
REGISTRY_PATH = REFERENCES_DIR / "templates_registry.json"
MANIFEST_PATH = TEMPLATES_DIR / "manifest.json"
THUMBS_DIR = DOCS_DIR / "showcase" / "thumbs"

# Built-in curated metadata defaults for existing templates without <meta name="ads-template">
BUILTIN_TEMPLATE_META: Dict[str, Dict[str, Any]] = {
    "poster_hero_composite": {
        "title": "Hero Composite 海报",
        "subtitle": "全屏底图 + 自适应渐变安全区遮罩 + 毛玻璃舱",
        "tag": "STATIC",
        "category": "poster",
        "default_width": 1920,
        "default_height": 1080,
        "ratio_label": "16:9",
        "supported_ratios": ["16:9", "9:16", "3:4", "1:1"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": True,
        "is_motion": False,
        "media_requirement": "single_hero",
        "style_anchors": ["apple-keynote", "linear-precision", "kinetic-campaign"],
        "tags": [
            "poster", "hero", "composite", "banner", "keynote", "launch", "cover",
            "海报", "主视觉", "头图", "发布会", "全屏底图", "毛玻璃", "活动封面",
        ],
    },
    "poster_swiss_grid": {
        "title": "Swiss Grid 瑞士网格海报",
        "subtitle": "12×6 瑞士国际主义基线网格 + 角标元数据栏",
        "tag": "STATIC",
        "category": "poster",
        "default_width": 1920,
        "default_height": 1080,
        "ratio_label": "16:9",
        "supported_ratios": ["16:9", "3:4", "9:16"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": True,
        "is_motion": False,
        "media_requirement": "none",
        "style_anchors": ["swiss-editorial", "dieter-rams-braun", "muji-aesop-quiet"],
        "tags": [
            "poster", "swiss", "grid", "typography", "editorial", "minimal", "exhibition",
            "瑞士网格", "海报", "排版", "极简", "展览", "纯文字", "杂志风",
        ],
    },
    "ui_bento_showcase": {
        "title": "Bento Grid 产品看板",
        "subtitle": "非对称 12 列特性模块 + KPI 指标与代码卡片组",
        "tag": "UI",
        "category": "ui_bento",
        "default_width": 1920,
        "default_height": 1080,
        "ratio_label": "16:9",
        "supported_ratios": ["16:9", "4:3"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": False,
        "is_motion": False,
        "media_requirement": "none",
        "style_anchors": ["linear-precision", "apple-keynote"],
        "tags": [
            "bento", "ui", "dashboard", "saas", "feature", "kpi", "product", "showcase",
            "看板", "便当盒", "特性展示", "产品卖点", "功能矩阵", "SaaS", "界面",
        ],
    },
    "slide_deck_master": {
        "title": "16:9 Slide Deck 演示文稿",
        "subtitle": "3 页母版（封面页 / 双栏对比页 / 核心指标页，支持 PPTX 导出）",
        "tag": "DECK",
        "category": "slide_deck",
        "default_width": 1920,
        "default_height": 1080,
        "ratio_label": "16:9",
        "supported_ratios": ["16:9"],
        "supports_slides": True,
        "slide_count": 3,
        "supports_safe_zone": False,
        "is_motion": False,
        "media_requirement": "single_hero",
        "style_anchors": ["apple-keynote", "linear-precision", "swiss-editorial"],
        "tags": [
            "slide", "deck", "ppt", "pptx", "presentation", "pitch", "keynote", "comparison", "kpi",
            "演示文稿", "幻灯片", "汇报", "路演", "双栏对比", "封面", "指标页",
        ],
    },
    "social_carousel_master": {
        "title": "小红书 / IG 3:4 滑动套图",
        "subtitle": "4 页系列卡片（封面 / 拆解 / 清单 / CTA 尾页）",
        "tag": "3:4",
        "category": "social",
        "default_width": 1200,
        "default_height": 1600,
        "ratio_label": "3:4",
        "supported_ratios": ["3:4", "4:5"],
        "supports_slides": True,
        "slide_count": 4,
        "supports_safe_zone": False,
        "is_motion": False,
        "media_requirement": "none",
        "style_anchors": ["swiss-editorial", "kinetic-campaign", "muji-aesop-quiet"],
        "tags": [
            "social", "carousel", "xiaohongshu", "xhs", "instagram", "cards", "checklist", "swipe",
            "小红书", "社媒", "套图", "图文", "干货卡片", "清单", "轮播", "公众号",
        ],
    },
    "og_card_master": {
        "title": "Open Graph 社交分享卡",
        "subtitle": "GitHub / 技术博客 / 社交媒体 1200×630 预览卡片",
        "tag": "OG",
        "category": "social",
        "default_width": 1200,
        "default_height": 630,
        "ratio_label": "OG",
        "supported_ratios": ["OG", "16:9"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": False,
        "is_motion": False,
        "media_requirement": "none",
        "style_anchors": ["linear-precision", "swiss-editorial"],
        "tags": [
            "og", "open graph", "social", "github", "blog", "share", "card", "meta", "cover",
            "分享卡", "博客封面", "开源项目", "社交预览", "文章头图",
        ],
    },
    "changelog_infographic": {
        "title": "Changelog 版本更新长图",
        "subtitle": "9:16 竖屏发布日志信息图（NEW / IMPROVED / FIXED 清晰分组）",
        "tag": "9:16",
        "category": "infographic",
        "default_width": 1080,
        "default_height": 1920,
        "ratio_label": "9:16",
        "supported_ratios": ["9:16", "3:4"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": False,
        "is_motion": False,
        "media_requirement": "none",
        "style_anchors": ["linear-precision", "dieter-rams-braun"],
        "tags": [
            "changelog", "release", "notes", "infographic", "mobile", "vertical", "update", "version",
            "更新日志", "版本发布", "长图", "信息图", "竖屏", "迭代公告",
        ],
    },
    "data_chart_infographic": {
        "title": "Data Chart 数据洞察看板",
        "subtitle": "矢量平滑折线面积图 + 对比柱状图 + 核心 KPI 洞察",
        "tag": "DATA",
        "category": "infographic",
        "default_width": 1920,
        "default_height": 1080,
        "ratio_label": "16:9",
        "supported_ratios": ["16:9", "4:3"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": False,
        "is_motion": False,
        "media_requirement": "none",
        "style_anchors": ["linear-precision", "dieter-rams-braun", "swiss-editorial"],
        "tags": [
            "data", "chart", "analytics", "infographic", "metrics", "kpi", "report", "benchmark", "svg",
            "数据图表", "洞察看板", "折线图", "柱状图", "研报", "性能对比", "增长报告",
        ],
    },
    "architecture_diagram_master": {
        "title": "Architecture 系统架构拓扑图",
        "subtitle": "三层架构泳道 + SVG 矢量箭头连线 + 底部遥测指标栏",
        "tag": "ARCH",
        "category": "diagram",
        "default_width": 1920,
        "default_height": 1080,
        "ratio_label": "16:9",
        "supported_ratios": ["16:9"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": False,
        "is_motion": False,
        "media_requirement": "none",
        "style_anchors": ["linear-precision", "dieter-rams-braun"],
        "tags": [
            "architecture", "diagram", "topology", "system", "pipeline", "workflow", "flowchart", "tech",
            "系统架构", "架构图", "拓扑图", "技术方案", "流程图", "泳道图", "数据流",
        ],
    },
    "motion_showreel_master": {
        "title": "Motion Showreel 代码动效",
        "subtitle": "确定性 window.renderAt(t) 动画 + SRT 口播对齐 + -16dB 混音",
        "tag": "MP4",
        "category": "motion",
        "default_width": 1920,
        "default_height": 1080,
        "ratio_label": "16:9",
        "supported_ratios": ["16:9", "9:16", "1:1"],
        "supports_slides": False,
        "slide_count": 1,
        "supports_safe_zone": False,
        "is_motion": True,
        "media_requirement": "none",
        "style_anchors": ["apple-keynote", "linear-precision", "kinetic-campaign"],
        "tags": [
            "motion", "video", "showreel", "animation", "mp4", "gif", "kinetic", "promo", "srt",
            "动效", "视频", "宣传片", "动态字体", "口播动画", "代码动效", "短片",
        ],
    },
}

CATEGORY_TAG_DEFAULTS: Dict[str, str] = {
    "poster": "STATIC",
    "ui_bento": "UI",
    "slide_deck": "DECK",
    "social": "SOCIAL",
    "infographic": "INFO",
    "diagram": "ARCH",
    "motion": "MP4",
}


def extract_meta_json(html_text: str) -> Dict[str, Any]:
    """Parse `<meta name="ads-template" content='{...}'>` or `<!-- ads-template: {...} -->`."""
    # Pattern 1: <meta name="ads-template" content='...'> (single or double quotes, attribute order agnostic)
    for m in re.finditer(r"<meta\b[^>]*>", html_text, flags=re.IGNORECASE | re.DOTALL):
        tag = m.group(0)
        if not re.search(r'\bname\s*=\s*["\']ads-template["\']', tag, flags=re.IGNORECASE):
            continue
        c_match = re.search(r"""\bcontent\s*=\s*(?:'([^']*)'|"([^"]*)")""", tag, flags=re.IGNORECASE | re.DOTALL)
        if c_match:
            raw = (c_match.group(1) if c_match.group(1) is not None else c_match.group(2)).strip()
            raw = raw.replace("&quot;", '"').replace("&#39;", "'").replace("&amp;", "&")
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError as exc:
                print(f"[WARN] Invalid JSON in <meta name='ads-template'>: {exc}", file=sys.stderr)

    # Pattern 2: HTML comment <!-- ads-template: { ... } -->
    cm = re.search(r"<!--\s*ads-template\s*:\s*(\{.*?\})\s*-->", html_text, flags=re.IGNORECASE | re.DOTALL)
    if cm:
        try:
            parsed = json.loads(cm.group(1))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass
    return {}


def extract_slots(html_text: str) -> List[str]:
    seen: set[str] = set()
    slots: List[str] = []
    for m in re.finditer(r'data-slot\s*=\s*["\']([^"\']+)["\']', html_text, flags=re.IGNORECASE):
        s = m.group(1).strip()
        if s and s not in seen:
            seen.add(s)
            slots.append(s)
    return slots


def infer_capabilities(html_text: str, stem: str) -> Dict[str, Any]:
    slide_nums = [int(n) for n in re.findall(r'data-slide\s*=\s*["\'](\d+)["\']', html_text, flags=re.IGNORECASE)]
    supports_slides = len(set(slide_nums)) > 1
    slide_count = max(slide_nums) if supports_slides else 1

    supports_safe_zone = bool(
        re.search(r'data-slot\s*=\s*["\'](?:hero-canvas|safe-zone-stage)["\']', html_text, flags=re.IGNORECASE)
        or "zone-left-column" in html_text
    )
    is_motion = bool(re.search(r"window\.renderAt\s*=", html_text) or "motion" in stem.lower())

    img_count = len(re.findall(r"<img\b", html_text, flags=re.IGNORECASE))
    if img_count >= 2:
        media_req = "multi_media"
    elif img_count == 1:
        media_req = "single_hero"
    else:
        media_req = "none"

    title_m = re.search(r"<title>(.*?)</title>", html_text, flags=re.IGNORECASE | re.DOTALL)
    html_title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else stem.replace("_", " ").title()

    return {
        "title": html_title,
        "supports_slides": supports_slides,
        "slide_count": slide_count,
        "supports_safe_zone": supports_safe_zone,
        "is_motion": is_motion,
        "media_requirement": media_req,
    }


def _infer_ratio_label(w: int, h: int) -> str:
    if w == 1200 and h == 630:
        return "OG"
    if w == h and w > 0:
        return "1:1"
    if w > 0 and h > 0:
        r = w / float(h)
        for label, val in [("16:9", 16 / 9), ("4:3", 4 / 3), ("3:4", 3 / 4), ("9:16", 9 / 16), ("4:5", 4 / 5)]:
            if abs(r - val) / val < 0.08:
                return label
    return f"{w}x{h}"


def inspect_template_file(html_path: Path) -> Dict[str, Any]:
    raw_bytes = html_path.read_bytes()
    html_text = raw_bytes.decode("utf-8", errors="ignore")
    stem = html_path.stem

    inferred = infer_capabilities(html_text, stem)
    builtin = BUILTIN_TEMPLATE_META.get(stem, {})
    meta = extract_meta_json(html_text)

    # Merge priority: inferred < builtin < explicit <meta name="ads-template">
    merged: Dict[str, Any] = {**inferred, **builtin, **meta}

    default_w = int(merged.get("default_width") or merged.get("width") or 1920)
    default_h = int(merged.get("default_height") or merged.get("height") or 1080)
    ratio_label = str(merged.get("ratio_label") or merged.get("ratio") or _infer_ratio_label(default_w, default_h))
    supported_ratios = list(merged.get("supported_ratios") or [ratio_label])
    category = str(merged.get("category") or ("motion" if merged.get("is_motion") else "poster")).lower()
    is_motion = bool(merged.get("is_motion", category == "motion"))
    supports_slides = bool(merged.get("supports_slides", False))
    slide_count = int(merged.get("slide_count", 1) or 1)
    if supports_slides and slide_count < 2:
        slide_count = max(2, inferred["slide_count"])
    supports_safe_zone = bool(merged.get("supports_safe_zone", False))
    media_req = str(merged.get("media_requirement") or inferred["media_requirement"])
    slots = meta.get("slots", extract_slots(html_text))

    tags = list(dict.fromkeys([str(t).strip() for t in merged.get("tags", []) if str(t).strip()]))
    if not tags:
        tags = [tok for tok in re.split(r"[_\-\s]+", stem) if tok] + [category, ratio_label]

    style_anchors = list(merged.get("style_anchors") or ["linear-precision"])
    tag_badge = str(merged.get("tag") or CATEGORY_TAG_DEFAULTS.get(category, "STATIC"))
    thumb_rel = str(merged.get("thumbnail") or f"docs/showcase/thumbs/{stem}.png")

    return {
        "id": str(merged.get("id") or stem),
        "filename": html_path.name,
        "title": str(merged.get("title") or stem.replace("_", " ").title()),
        "subtitle": str(merged.get("subtitle") or ""),
        "tag": tag_badge,
        "category": category,
        "default_width": default_w,
        "default_height": default_h,
        "ratio_label": ratio_label,
        "supported_ratios": supported_ratios,
        "supports_slides": supports_slides,
        "slide_count": slide_count,
        "supports_safe_zone": supports_safe_zone,
        "is_motion": is_motion,
        "supports_pptx": meta.get("supports_pptx", not is_motion),
        **({"audit_views": meta["audit_views"]} if "audit_views" in meta else {}),
        "slots": slots,
        "tags": tags,
        "style_anchors": style_anchors,
        "media_requirement": media_req,
        "thumbnail": thumb_rel,
        "sha256": hashlib.sha256(raw_bytes).hexdigest(),
    }


def build_manifest_entry(rec: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a rich registry record into backward-compatible manifest.json format (M14 SSOT)."""
    slides_list = list(range(1, rec["slide_count"] + 1)) if rec["supports_slides"] else None
    size_str = f"{rec['default_width']}x{rec['default_height']}"
    if rec["is_motion"]:
        audit_views: List[Dict[str, Any]] = []
    elif rec["supports_slides"] and rec["id"] == "slide_deck_master":
        audit_views = [{"size": size_str, "query": f"slide={i}"} for i in range(1, rec["slide_count"] + 1)]
    elif rec["supports_slides"]:
        audit_views = [{"size": size_str, "query": "slide=1"}]
    else:
        audit_views = [{"size": size_str, "query": None}]

    return {
        "id": rec["id"],
        "file": rec["filename"],
        "title": rec["title"],
        "subtitle": rec["subtitle"],
        "tag": rec["tag"],
        "category": "motion" if rec["is_motion"] else "static",
        "semantic_category": rec["category"],
        "width": rec["default_width"],
        "height": rec["default_height"],
        "ratio": rec["ratio_label"],
        "slides": slides_list,
        "supports_motion": rec["is_motion"],
        "supports_safe_zone": rec["supports_safe_zone"],
        "supports_pptx": rec["supports_pptx"],
        "slots": rec["slots"],
        "tags": rec["tags"],
        "style_anchors": rec["style_anchors"],
        "media_requirement": rec["media_requirement"],
        "thumbnail": rec["thumbnail"],
        "audit_views": rec.get("audit_views", audit_views),
    }


def render_template_thumbnails(
    records: List[Dict[str, Any]],
    templates_dir: Path = TEMPLATES_DIR,
    thumbs_dir: Path = THUMBS_DIR,
    only_ids: Optional[List[str]] = None,
    thumb_width: int = 480,
) -> Dict[str, Any]:
    """Render lightweight PNG thumbnails for templates using Playwright + Pillow."""
    from PIL import Image
    from playwright.sync_api import sync_playwright

    thumbs_dir.mkdir(parents=True, exist_ok=True)
    rendered: List[str] = []
    errors: List[str] = []
    filter_set = set(only_ids) if only_ids else None

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            for rec in records:
                if filter_set and rec["id"] not in filter_set:
                    continue
                tpl_path = templates_dir / rec["filename"]
                if not tpl_path.exists():
                    continue
                w = int(rec["default_width"])
                h = int(rec["default_height"])
                page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                try:
                    url = tpl_path.resolve().as_uri()
                    if rec["supports_slides"]:
                        url += "?slide=1"
                    elif rec["is_motion"]:
                        url += "?manual=1"
                    page.goto(url, wait_until="load", timeout=20000)
                    if rec["is_motion"]:
                        page.evaluate("() => { if (typeof window.renderAt === 'function') window.renderAt(1.6); }")
                    page.wait_for_timeout(150)
                    raw_png = page.screenshot(type="png")
                    out_path = thumbs_dir / f"{rec['id']}.png"
                    import io

                    with Image.open(io.BytesIO(raw_png)) as im:
                        new_h = max(1, int(round(h * (thumb_width / float(w)))))
                        im.resize((thumb_width, new_h), Image.Resampling.LANCZOS).save(
                            out_path, format="PNG", optimize=True
                        )
                    rendered.append(str(out_path))
                except Exception as exc:
                    errors.append(f"{rec['id']}: {exc}")
                finally:
                    page.close()
        finally:
            browser.close()

    return {"rendered": len(rendered), "paths": rendered, "errors": errors}


def sync_templates(
    templates_dir: Path = TEMPLATES_DIR,
    registry_path: Path = REGISTRY_PATH,
    docs_dir: Path = DOCS_DIR,
    render_thumbs: bool = False,
    only_thumb_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    html_files = sorted(templates_dir.glob("*.html"))
    # Preserve curated showcase order first, then alphabetical for any new templates
    curated_order = list(BUILTIN_TEMPLATE_META.keys())

    def _sort_key(p: Path) -> Tuple[int, str]:
        try:
            return (curated_order.index(p.stem), p.name)
        except ValueError:
            return (len(curated_order), p.name)

    html_files.sort(key=_sort_key)
    records = [inspect_template_file(p) for p in html_files]

    # Include literal HTML, CSS and JS references (including initially hidden cards).
    library = templates_dir.parent / "assets" / "library"
    references = {
        match
        for src in html_files
        for match in re.findall(r"\.\./assets/library/([\w./-]+\.\w+)", src.read_text(encoding="utf-8"))
    }
    for relative in sorted(references):
        asset = library / relative
        if not asset.resolve().is_relative_to(library.resolve()) or not asset.is_file():
            raise FileNotFoundError(f"Missing template asset: {relative}")
        destination = docs_dir / "assets" / "library" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if asset.resolve() != destination.resolve():
            shutil.copy2(asset, destination)

    registry_payload = {
        "schema_version": "2.1",
        "total_templates": len(records),
        "categories": sorted({r["category"] for r in records}),
        "templates": records,
    }
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    registry_json = json.dumps(registry_payload, ensure_ascii=False, indent=2) + "\n"
    registry_path.write_text(registry_json, encoding="utf-8")

    # Keep manifest.json synchronized with the same SSOT
    manifest_payload = {
        "schema_version": "2.0",
        "templates": [build_manifest_entry(r) for r in records],
    }
    manifest_json = json.dumps(manifest_payload, ensure_ascii=False, indent=2) + "\n"
    (templates_dir / "manifest.json").write_text(manifest_json, encoding="utf-8")

    # Sync templates, registry, and manifest into docs/
    docs_templates_dir = docs_dir / "templates"
    docs_templates_dir.mkdir(parents=True, exist_ok=True)
    copied_html: List[str] = []
    for src in html_files:
        shutil.copy2(src, docs_templates_dir / src.name)
        copied_html.append(src.name)

    # Also remove stale HTML files in docs/templates/ that no longer exist in templates_dir
    valid_names = {src.name for src in html_files}
    removed_stale: List[str] = []
    for dst in sorted(docs_templates_dir.glob("*.html")):
        if dst.name not in valid_names:
            dst.unlink()
            removed_stale.append(dst.name)

    (docs_dir / "templates_registry.json").write_text(registry_json, encoding="utf-8")
    (docs_templates_dir / "manifest.json").write_text(manifest_json, encoding="utf-8")

    thumbs_summary: Optional[Dict[str, Any]] = None
    if render_thumbs:
        thumbs_summary = render_template_thumbnails(
            records=records,
            templates_dir=templates_dir,
            thumbs_dir=docs_dir / "showcase" / "thumbs",
            only_ids=only_thumb_ids,
        )

    return {
        "status": "PASS",
        "total_templates": len(records),
        "categories": registry_payload["categories"],
        "registry_path": str(registry_path.resolve()),
        "docs_registry_path": str((docs_dir / "templates_registry.json").resolve()),
        "synced_templates": copied_html,
        "removed_stale": removed_stale,
        "thumbnails": thumbs_summary,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build templates_registry.json and synchronize master templates into docs/."
    )
    parser.add_argument("--templates-dir", type=Path, default=TEMPLATES_DIR, help="Source templates directory")
    parser.add_argument("--registry", type=Path, default=REGISTRY_PATH, help="Output templates_registry.json path")
    parser.add_argument("--docs-dir", type=Path, default=DOCS_DIR, help="Target docs directory")
    parser.add_argument("--render-thumbs", action="store_true", help="Render lightweight Playwright PNG thumbnails into docs/showcase/thumbs/")
    parser.add_argument("--only-thumb", action="append", default=[], help="Render thumbnails only for specified template ID(s)")
    parser.add_argument("--compact", action="store_true", help="Print compact single-line JSON")
    args = parser.parse_args()

    result = sync_templates(
        templates_dir=args.templates_dir,
        registry_path=args.registry,
        docs_dir=args.docs_dir,
        render_thumbs=args.render_thumbs,
        only_thumb_ids=args.only_thumb or None,
    )
    if args.compact:
        print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
