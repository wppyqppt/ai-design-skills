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

import json
from typing import Optional

try:
    from mcp.server.mcpserver import MCPServer  # mcp >= 2.0
except ModuleNotFoundError:  # pragma: no cover - compatibility with mcp 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[assignment]

from . import api
from .registry import load_template_manifest
from .tokens import list_brands

mcp = MCPServer("ai-design-skills")


@mcp.resource("design://templates")
def templates_manifest_resource() -> str:
    """Declarative manifest of all offline static & motion master templates."""
    return json.dumps(load_template_manifest(), ensure_ascii=False, indent=2)


@mcp.resource("design://brands")
def brands_catalog_resource() -> str:
    """Catalog of installed 96-variable WCAG Brand Design Token presets."""
    return json.dumps({"brands": list_brands()}, ensure_ascii=False, indent=2)


@mcp.tool()
def query_design_assets(
    query: Optional[str] = None,
    asset_type: str = "any",
    ratio: Optional[str] = None,
    prefer_zone: Optional[str] = None,
    target_hex: Optional[str] = None,
    brightness: Optional[str] = None,
    current_color: bool = False,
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
    Optionally auto-fetches & caches missing assets from Iconify, LobeHub AI Icons, Openverse CC0,
    or configured stock APIs (Pexels/Pixabay/Unsplash).
    Returns compact JSON with safe zones, dominant hex palettes, and recommended text tone.
    """
    res = api.query_design_assets(
        query=query,
        asset_type=asset_type,
        ratio=ratio,
        prefer_zone=prefer_zone,
        target_hex=target_hex,
        brightness=brightness,
        current_color=current_color,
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
def generate_brand_tokens(
    name: str,
    hex_color: Optional[str] = None,
    from_image: Optional[str] = None,
    mode: Optional[str] = None,
    out_dir: Optional[str] = None,
    no_preview: bool = False,
) -> str:
    """
    Generate a WCAG AA-verified 96-variable Brand Design Token JSON and HTML swatch preview
    from either an anchor Hex color (e.g. '#0D9488') or a local reference image path.
    """
    res = api.generate_brand_tokens(
        name=name,
        hex_color=hex_color,
        from_image=from_image,
        mode=mode,
        out_dir=out_dir,
        no_preview=no_preview,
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
    export_formats: Optional[str] = None,
    out_dir: Optional[str] = None,
) -> str:
    """
    Render a deterministic `window.renderAt(t)` code-motion HTML file, verify bit-level
    determinism and keyframe DOM geometry, generate a 9-frame Contact Sheet, and optionally
    export FFmpeg MP4/GIF with voiceover + restrained -16dB SFX auto-mixing.
    """
    res = api.render_motion_preview(
        html_path=html_path,
        size=size,
        fps=fps,
        brand=brand,
        srt_path=srt_path,
        audio_path=audio_path,
        mix_sfx=mix_sfx,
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


def main() -> int:
    mcp.run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
