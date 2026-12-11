"""
FastMCP stdio Server for `ai-design-skills`.

Exposes 5 structured design & motion tools to any MCP-compatible coding agent
(Claude Code, Cursor, Antigravity, Windsurf):
  - query_design_assets
  - generate_brand_tokens
  - render_and_audit_static
  - render_motion_preview
  - sync_srt_timeline
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import re
import tempfile
import time
from pathlib import Path
from typing import Optional

try:
    from mcp.server.mcpserver import MCPServer  # mcp >= 2.0
except ModuleNotFoundError:  # pragma: no cover - compatibility with mcp 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[assignment]

from mcp.types import CallToolResult, TextContent

from . import api
from .paths import REPO_ROOT, SKILL_ROOT, TEMPLATES_DIR
from .registry import load_template_manifest
from .tokens import list_brands, load_brand_tokens

STUDIO_APP_URI = "ui://ai-design-skills/studio.html"
STUDIO_APP_HTML_PATH = Path(__file__).resolve().parent / "ui" / "studio_app.html"

STUDIO_PANE_META = {
    "ui": {"resourceUri": STUDIO_APP_URI},
    "com.google.antigravity/ui": {
        "entrypoints": [
            {"type": "aux_pane", "title": "Design Studio"},
            {"type": "global", "title": "Design Studio"},
        ]
    },
}

APP_ONLY_META = {"ui": {"visibility": ["app"]}}

mcp = MCPServer("ai-design-skills")


@mcp.resource("design://templates")
def templates_manifest_resource() -> str:
    """Declarative manifest of all offline static & motion master templates."""
    return json.dumps(load_template_manifest(), ensure_ascii=False, indent=2)


@mcp.resource("design://brands")
def brands_catalog_resource() -> str:
    """Catalog of installed 96-variable WCAG Brand Design Token presets."""
    return json.dumps({"brands": list_brands()}, ensure_ascii=False, indent=2)


@mcp.resource("design://blocks")
def atomic_blocks_catalog_resource() -> str:
    """Catalog of all 16 responsive atomic page blocks and built-in multi-slide deck presets."""
    return json.dumps(api.list_atomic_blocks(), ensure_ascii=False, indent=2)


@mcp.tool()
def query_design_assets(
    query: Optional[str] = None,
    icons: Optional[str] = None,
    asset_type: str = "any",
    ratio: Optional[str] = None,
    prefer_zone: Optional[str] = None,
    target_hex: Optional[str] = None,
    brightness: Optional[str] = None,
    current_color: bool = False,
    include_brands: bool = False,
    force_remote: bool = False,
    icon_set: Optional[str] = None,
    local_only: Optional[bool] = None,
    fetch_iconify: bool = False,
    fetch_lobe_icon: bool = False,
    fetch_openverse: bool = False,
    fetch_stock: bool = False,
    fetch_remote: bool = False,
    top_k: int = 5,
) -> str:
    """
    Search the Asset-Driven Designer SQLite+FTS5 database using keywords, CIE Lab perceptual
    color distance, 3x3 safe-zone edge variance, aspect ratio, and brightness targeting.
    Excludes third-party brand logos on `asset_type='icon'` unless `include_brands=True`.
    Optionally auto-fetches & caches missing assets from Iconify (locked to `icon_set`:
    lucide|tabler|phosphor for AP-10 stroke consistency), LobeHub AI Icons, Openverse CC0,
    or configured stock APIs (Pexels/Pixabay/Unsplash). Use `force_remote=True` to bypass
    the local >=0.65 shortcut.
    """
    res = api.query_design_assets(
        query=query,
        icons=icons,
        asset_type=asset_type,
        ratio=ratio,
        prefer_zone=prefer_zone,
        target_hex=target_hex,
        brightness=brightness,
        current_color=current_color,
        include_brands=include_brands,
        force_remote=force_remote,
        icon_set=icon_set,
        local_only=local_only,
        fetch_iconify=fetch_iconify,
        fetch_lobe_icon=fetch_lobe_icon,
        fetch_openverse=fetch_openverse,
        fetch_stock=fetch_stock,
        fetch_remote=fetch_remote,
        top_k=top_k,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def query_design_templates(
    query: Optional[str] = None,
    category: Optional[str] = None,
    ratio: Optional[str] = None,
    has_media: Optional[bool] = None,
    is_motion: Optional[bool] = None,
    include_remote: bool = False,
    top_k: int = 3,
) -> str:
    """
    Semantically search master HTML templates by bilingual Chinese/English keywords, category
    (poster/ui_bento/slide_deck/social/infographic/diagram/motion), aspect ratio, media requirement,
    and motion capability. Returns top-K matching template paths and `data-slot` contracts.
    """
    res = api.query_design_templates(
        query=query,
        category=category,
        ratio=ratio,
        has_media=has_media,
        is_motion=is_motion,
        include_remote=include_remote,
        top_k=top_k,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def list_atomic_blocks() -> str:
    """
    List all 16 responsive atomic page blocks (Cover, Content, Data, Story) and built-in
    multi-slide deck JSON presets for use with `assemble_design_deck`.
    """
    return json.dumps(api.list_atomic_blocks(), ensure_ascii=False, indent=2)


@mcp.tool()
def assemble_design_deck(
    deck_spec_json: str,
    out_html_path: str,
    brand: Optional[str] = None,
    ratio: Optional[str] = None,
    run_audit: bool = False,
    export_pptx_path: Optional[str] = None,
) -> str:
    """
    Assemble a zero-dependency multi-slide 16:9 PPT deck or 3:4 social carousel HTML from
    a declarative atomic blocks JSON spec (or JSON file path). Optionally runs Playwright
    all-slides auditing (`run_audit=True`) and exports natively editable PowerPoint (`.pptx`).
    """
    res = api.assemble_design_deck(
        spec=deck_spec_json,
        out_path=out_html_path,
        brand=brand,
        ratio=ratio,
        run_audit=run_audit,
        export_pptx_path=export_pptx_path,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def generate_brand_tokens(
    name: str,
    hex_color: Optional[str] = None,
    from_image: Optional[str] = None,
    mode: Optional[str] = None,
    out_dir: Optional[str] = None,
    no_preview: bool = False,
    neutral_temp: str = "auto",
    neutral_tint: Optional[str] = None,
    accent_hex: Optional[str] = None,
    font_style: str = "auto",
    bg_hex: Optional[str] = None,
    ink_hex: Optional[str] = None,
    monochrome: bool = False,
    style: str = "default",
    palette_extra: Optional[str] = None,
) -> str:
    """
    Generate a WCAG AA-verified 102-variable Brand Design Token JSON and HTML swatch preview
    from either an anchor Hex color (e.g. '#0D9488') or a local reference image path.
    Supports decoupled substrate temperature (`neutral_temp`: auto|warm|paper|cool|stone|graphite),
    neutral tint control (`neutral_tint`: none|low|medium), optional dual-accent contrast color
    (`accent_hex`), explicit display font locking (`font_style`: auto|sans|serif|mono), exact canvas/ink
    pinning (`bg_hex`, `ink_hex`), luxury same-hue metallic mode (`monochrome=True`), and surface style
    presets (`style`: default|neo-brutalism).
    """
    res = api.generate_brand_tokens(
        name=name,
        hex_color=hex_color,
        from_image=from_image,
        mode=mode,
        out_dir=out_dir,
        no_preview=no_preview,
        neutral_temp=neutral_temp,
        neutral_tint=neutral_tint,
        accent_hex=accent_hex,
        font_style=font_style,
        bg_hex=bg_hex,
        ink_hex=ink_hex,
        monochrome=monochrome,
        style=style,
        palette_extra=palette_extra,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def render_and_audit_static(
    html_path: str,
    size: str = "1920x1080",
    scale: float = 2.0,
    brand: Optional[str] = None,
    query_string: Optional[str] = None,
    export_formats: Optional[str] = None,
    out_dir: Optional[str] = None,
    auto_fix: bool = False,
    max_fix_rounds: int = 3,
    fixed_html_out: Optional[str] = None,
    all_slides: bool = False,
    full_page: bool = False,
    layout_mode: Optional[str] = None,
    click_selectors: Optional[str] = None,
) -> str:
    """
    Render an HTML/SVG design in Playwright Chromium, run automated DOM + pixel-level contrast
    + AP-19 image-bleed + Refactoring UI auditing, optionally self-heal layout/contrast/bleed
    violations with `auto_fix=True`, and export @2x PNG and/or vector PDF.
    """
    res = api.render_and_audit_static(
        html_path=html_path,
        size=size,
        scale=scale,
        brand=brand,
        query_string=query_string,
        export_formats=export_formats,
        out_dir=out_dir,
        auto_fix=auto_fix,
        max_fix_rounds=max_fix_rounds,
        fixed_html_out=fixed_html_out,
        all_slides=all_slides,
        full_page=full_page,
        layout_mode=layout_mode,
        click_selectors=click_selectors,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def export_editable_pptx(
    html_path: str,
    out_path: str,
    size: str = "1920x1080",
    brand: Optional[str] = None,
    query_string: Optional[str] = None,
    single_slide: bool = False,
) -> str:
    """
    Export an HTML/CSS design or multi-slide deck into a natively editable PowerPoint (.pptx)
    file with real textboxes, rounded card shapes, translucent scrims, and raster/vector assets.
    """
    res = api.export_editable_pptx(
        html_path=html_path,
        out_path=out_path,
        size=size,
        brand=brand,
        query_string=query_string,
        single_slide=single_slide,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def render_motion_preview(
    html_path: str,
    size: str = "1280x720",
    fps: int = 30,
    brand: Optional[str] = None,
    srt_path: Optional[str] = None,
    audio_path: Optional[str] = None,
    mix_sfx: bool = False,
    bgm: str = "none",
    export_formats: Optional[str] = None,
    out_dir: Optional[str] = None,
) -> str:
    """
    Render a deterministic `window.renderAt(t)` code-motion HTML file, verify bit-level
    determinism and keyframe DOM geometry, generate a 9-frame Contact Sheet, and optionally
    export FFmpeg MP4/GIF with voiceover + procedural BGM (`ambient`/`pulse` with auto voiceover
    ducking) + restrained -16dB SFX auto-mixing.
    """
    res = api.render_motion_preview(
        html_path=html_path,
        size=size,
        fps=fps,
        brand=brand,
        srt_path=srt_path,
        audio_path=audio_path,
        mix_sfx=mix_sfx,
        bgm=bgm,
        export_formats=export_formats,
        out_dir=out_dir,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def sync_srt_timeline(
    srt_text_or_path: str,
    fps: int = 30,
    shots: int = 3,
    lead_ms: int = 60,
    min_sfx_gap: float = 1.8,
) -> str:
    """
    Align raw SRT subtitle text or an .srt/.vtt/.json file path into a breath-pause-aligned
    `TIMELINE_SPEC` JSON with 60ms visual anticipation and restrained SFX cue timestamps.
    """
    res = api.sync_srt_timeline(
        srt_input=srt_text_or_path,
        fps=fps,
        shots=shots,
        lead_ms=lead_ms,
        min_sfx_gap=min_sfx_gap,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def generate_launch_kit(
    source: str = ".",
    out_dir: Optional[str] = None,
    brand: str = "default_tech",
    hex_color: Optional[str] = None,
    mode: Optional[str] = None,
    lang: str = "auto",
    with_video: bool = False,
    with_ph: bool = True,
    with_changelog: bool = True,
    make_zip: bool = False,
    scale: float = 2.0,
    provider: str = "smart-local",
) -> str:
    """
    Global Developer Launch Engine: reads any local repo, README, GitHub URL (`owner/repo`),
    or product website URL and generates a complete bilingual (`auto|en|zh`) Auto-Fix-verified
    launch package:
      - GitHub / Blog Open Graph Card (1200x630 PNG)
      - 9-Node Fully Customized System Architecture Diagram (1920x1080 PNG)
      - Product Hunt 1270x760 3-Slide Gallery Pack (`with_ph=True`)
      - Release Changelog 9:16 Vertical Infographic (`with_changelog=True`)
      - 5-Slide Native Editable Pitch Deck (HTML + .pptx + multi-page vector .pdf)
      - 4-Card Xiaohongshu / IG 3:4 Social Carousel (1200x1600 PNG x 4)
      - Optional Narrated Promo Video (`with_video=True`) & release `.zip` archive (`make_zip=True`)
      - Multi-platform `LAUNCH_POST.md` (Product Hunt + X + Show HN / 掘金 + V2EX) & Review Board
    """
    res = api.generate_launch_kit(
        source=source,
        out_dir=out_dir,
        brand=brand,
        hex_color=hex_color,
        mode=mode,
        lang=lang,
        with_video=with_video,
        with_ph=with_ph,
        with_changelog=with_changelog,
        make_zip=make_zip,
        scale=scale,
        provider=provider,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def render_wechat_article(
    markdown_source: str,
    theme: str = "editorial_serif",
    hex_color: Optional[str] = None,
    account_name: str = "AI Design Skills",
    author: str = "编辑部",
    issue_label: Optional[str] = None,
    cta_text: Optional[str] = None,
    cover_variant: str = "auto",
    out_dir: Optional[str] = None,
    export_long_img: bool = True,
    export_cover: bool = True,
    scale: float = 2.0,
) -> str:
    """
    Convert a Markdown file path or raw Markdown article into a WeChat Official Account
    publishing kit: pure WeChat-compatible inline-style HTML (zero external CSS variables so
    pasting into mp.weixin.qq.com keeps 100% styling), interactive multi-skin preview shell
    (6 skins incl. stone_monograph & night_darkroom, ClipboardItem rich-HTML copy, 1:1 crop guide),
    optional 750px full-page mobile long image PNG, and optional paired 2.35:1 (900x383 @2x) cover PNG.
    """
    res = api.render_wechat_article(
        markdown_source=markdown_source,
        theme=theme,
        hex_color=hex_color,
        account_name=account_name,
        author=author,
        issue_label=issue_label,
        cta_text=cta_text,
        cover_variant=cover_variant,
        out_dir=out_dir,
        export_long_img=export_long_img,
        export_cover=export_cover,
        scale=scale,
    )
    compact = {k: v for k, v in res.items() if k != "inline_html"}
    compact["inline_html_length"] = len(res.get("inline_html", ""))
    return json.dumps(compact, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Antigravity / SEP-1865 MCP App — Interactive Design Studio Side Pane
# ---------------------------------------------------------------------------
def _inline_local_assets_for_csp(html: str, base_dir: Path) -> str:
    """Convert relative ../assets/... image URIs to inline data: URIs for strict MCP App CSP."""

    def _repl(match: re.Match) -> str:
        prefix, rel_path, suffix = match.group(1), match.group(2), match.group(3)
        if rel_path.startswith(("data:", "http://", "https://", "#")):
            return match.group(0)
        resolved = (base_dir / rel_path).resolve()
        if not resolved.exists() or not resolved.is_file():
            return match.group(0)
        if resolved.stat().st_size > 2_500_000:
            return match.group(0)
        mime = mimetypes.guess_type(str(resolved))[0] or "application/octet-stream"
        b64 = base64.b64encode(resolved.read_bytes()).decode("ascii")
        return f"{prefix}data:{mime};base64,{b64}{suffix}"

    html = re.sub(r"""(src=["'])(\.\./assets/[^"']+)(["'])""", _repl, html)
    html = re.sub(r"""(url\(["']?)(\.\./assets/[^"')]+)(["']?\))""", _repl, html)
    return html


@mcp.resource(
    STUDIO_APP_URI,
    name="Design Studio App",
    mime_type="text/html;profile=mcp-app",
    meta={"ui": {"prefersBorder": False}},
)
def studio_app_html() -> str:
    """Self-contained single-file MCP App UI for the interactive Design Studio."""
    override = os.environ.get("ADS_APP_HTML")
    target = Path(override).expanduser() if override else STUDIO_APP_HTML_PATH
    if not target.exists():
        return "<!DOCTYPE html><html><body><p>Studio MCP App bundle not built yet. Run `npm --prefix mcp_app run build`.</p></body></html>"
    return target.read_text(encoding="utf-8")


@mcp.tool(name="open_design_studio", title="Design Studio", meta=STUDIO_PANE_META)
def open_design_studio(
    template: Optional[str] = None,
    brand: Optional[str] = None,
    slide: int = 1,
) -> CallToolResult:
    """
    Open the interactive Asset-Driven Designer Visual Studio inside Antigravity's side pane
    or sidebar. Supports live template switching, dynamic [data-slot] editing, 6% safe guides,
    WCAG brand synthesis, Playwright pixel audit + Auto-Fix, and PNG/PDF/PPTX export.
    """
    manifest = load_template_manifest()
    templates = [
        {
            "id": t.get("id", ""),
            "file": t.get("file", ""),
            "title": t.get("title", t.get("file", "")),
            "width": int(t.get("width", 1920)),
            "height": int(t.get("height", 1080)),
            "ratio": t.get("ratio", "16:9"),
            "slides": t.get("slides"),
        }
        for t in manifest.get("templates", [])
    ]
    brands = [{"id": b["id"], "name": b["name"], "mode": b["mode"]} for b in list_brands()]
    selected_tpl = template or (templates[0]["file"] if templates else "poster_hero_composite.html")
    if not selected_tpl.endswith(".html"):
        selected_tpl = f"{selected_tpl}.html"
    selected_brand = brand or "default_tech"

    payload = {
        "template": selected_tpl,
        "brand": selected_brand,
        "slide": max(1, int(slide or 1)),
        "templates": templates,
        "brands": brands,
    }
    summary_text = (
        f"Opened interactive Design Studio ({selected_tpl}, brand={selected_brand}, "
        f"{len(templates)} templates & {len(brands)} brands available)."
    )
    return CallToolResult(
        content=[TextContent(type="text", text=summary_text)],
        structured_content=payload,
    )


@mcp.tool(meta=APP_ONLY_META)
def app_load_template(
    template: str = "poster_hero_composite.html",
    brand: str = "default_tech",
    slide: int = 1,
) -> str:
    """App-only: load a template HTML with CSP-safe inline data: URIs and brand tokens."""
    fname = template if template.endswith(".html") else f"{template}.html"
    tpl_path = (TEMPLATES_DIR / Path(fname).name).resolve()
    if not tpl_path.exists():
        return json.dumps({"error": f"Template not found: {fname}"}, ensure_ascii=False)

    raw_html = tpl_path.read_text(encoding="utf-8")
    inlined = _inline_local_assets_for_csp(raw_html, tpl_path.parent)
    if slide and ".slide-page" in inlined:
        slide_script = (
            f"<script>window.addEventListener('DOMContentLoaded',()=>{{const s=document.querySelectorAll('.slide-page[data-slide]');"
            f"if(s.length){{document.body.classList.add('single-slide-mode');s.forEach(el=>el.classList.toggle('is-active',el.getAttribute('data-slide')==='{int(slide)}'));}}}});</script>"
        )
        inlined = inlined.replace("</body>", f"{slide_script}</body>")

    manifest = load_template_manifest()
    meta = next((t for t in manifest.get("templates", []) if t.get("file") == tpl_path.name), {})
    tokens = load_brand_tokens(brand)
    return json.dumps(
        {
            "template": tpl_path.name,
            "width": int(meta.get("width", 1920)),
            "height": int(meta.get("height", 1080)),
            "brand_tokens": tokens,
            "html": inlined,
        },
        ensure_ascii=False,
    )


@mcp.tool(meta=APP_ONLY_META)
def app_run_audit(
    html: str,
    width: int = 1920,
    height: int = 1080,
    auto_fix: bool = False,
) -> str:
    """App-only: execute in-process BrowserPool DOM + pixel audit and optional Auto-Fix."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html)
        tmp_html = Path(tf.name)
    tmp_healed: Optional[Path] = Path(tempfile.mkstemp(suffix="_healed.html")[1]) if auto_fix else None
    try:
        rep = api.render_and_audit_static(
            html_path=str(tmp_html),
            size=f"{int(width)}x{int(height)}",
            scale=1.0,
            auto_fix=auto_fix,
            max_fix_rounds=4,
            fixed_html_out=str(tmp_healed) if tmp_healed else None,
        )
        run0 = rep.get("runs", [{}])[0]
        out = {
            "overall_status": rep["overall_status"],
            "total_errors": rep["total_errors"],
            "total_warnings": rep["total_warnings"],
            "errors": run0.get("errors", []),
            "warnings": run0.get("warnings", []),
            "auto_fix": run0.get("auto_fix"),
        }
        if tmp_healed and tmp_healed.exists():
            out["healed_html"] = tmp_healed.read_text(encoding="utf-8")
        return json.dumps(out, ensure_ascii=False)
    finally:
        tmp_html.unlink(missing_ok=True)
        if tmp_healed:
            tmp_healed.unlink(missing_ok=True)


@mcp.tool(meta=APP_ONLY_META)
def app_synthesize_brand(
    name: str = "custom_brand",
    hex_color: str = "#0D9488",
    mode: str = "dark",
) -> str:
    """App-only: synthesize 96-var WCAG AA Brand Design Tokens from an anchor hex color."""
    with tempfile.TemporaryDirectory(prefix="ads_app_brand_") as tmp:
        res = api.generate_brand_tokens(
            name=name,
            hex_color=hex_color,
            mode=mode,
            out_dir=tmp,
            no_preview=True,
        )
        res["tokens"] = json.loads(Path(res["json_path"]).read_text(encoding="utf-8"))
        return json.dumps(res, ensure_ascii=False)


@mcp.tool(meta=APP_ONLY_META)
def app_export_artifact(
    html: str,
    template: str = "design.html",
    width: int = 1920,
    height: int = 1080,
    format: str = "png",
) -> str:
    """App-only: export PNG, vector PDF, or natively editable PPTX to workspace exports dir."""
    exports_dir = REPO_ROOT / "web_studio" / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    stem = f"mcp_{Path(template).stem}_{int(time.time())}"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html)
        tmp_html = Path(tf.name)
    try:
        fmt = format.lower().strip()
        if fmt == "pptx":
            out_pptx = exports_dir / f"{stem}.pptx"
            res = api.export_editable_pptx(
                html_path=str(tmp_html),
                out_path=str(out_pptx),
                size=f"{int(width)}x{int(height)}",
            )
            p = Path(res["pptx_path"])
            return json.dumps({"status": "PASS", "format": "pptx", "filename": p.name, "path": str(p), "uri": p.as_uri()}, ensure_ascii=False)
        rep = api.render_and_audit_static(
            html_path=str(tmp_html),
            size=f"{int(width)}x{int(height)}",
            scale=2.0,
            export_formats=fmt if fmt in ("png", "pdf") else "png",
            out_dir=str(exports_dir),
        )
        exps = rep.get("runs", [{}])[0].get("exports", [])
        if not exps:
            return json.dumps({"error": "No export artifact generated"}, ensure_ascii=False)
        p = Path(exps[0]["path"])
        return json.dumps({"status": "PASS", "format": fmt, "filename": p.name, "path": str(p), "uri": p.as_uri()}, ensure_ascii=False)
    finally:
        tmp_html.unlink(missing_ok=True)


def main() -> int:
    mcp.run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
