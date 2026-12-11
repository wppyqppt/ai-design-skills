"""High-level in-process Python API facade for `design_core` backed by BrowserPool."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from .audit.runner import audit_and_render
from .exporters.pptx import export_html_to_pptx
from .packs import list_template_packs, pull_template_or_pack, search_templates
from .paths import DEFAULT_DB_PATH, SCRIPTS_DIR
from .tokens import parse_size

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _run_script_json(script_name: str, args: List[str], timeout: int = 180) -> Dict[str, Any]:
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name), *args]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(f"{script_name} failed (exit {proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}")
    return json.loads(proc.stdout)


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
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    args: List[str] = ["--type", asset_type, "--top-k", str(top_k), "--auto-ingest"]
    args += ["--db", db_path or str(DEFAULT_DB_PATH)]
    if query:
        args += ["--query", query]
    if icons:
        args += ["--icons", icons]
    if ratio:
        args += ["--ratio", ratio]
    if prefer_zone:
        args += ["--prefer-zone", prefer_zone]
    if target_hex:
        args += ["--target-hex", target_hex]
    if brightness:
        args += ["--brightness", brightness]
    if current_color:
        args.append("--current-color")
    if include_brands:
        args.append("--include-brands")
    if force_remote:
        args.append("--force-remote")
    if icon_set:
        args += ["--icon-set", icon_set]
    if local_only is True:
        args.append("--local-only")
    elif local_only is False:
        args.append("--no-local-only")
    if fetch_iconify:
        args.append("--fetch-iconify")
    if fetch_lobe_icon:
        args.append("--fetch-lobe-icon")
    if fetch_openverse:
        args.append("--fetch-openverse")
    if fetch_stock:
        args.append("--fetch-stock")
    if fetch_remote:
        args.append("--fetch-remote")
    timeout = 90 if any((icons, force_remote, fetch_iconify, fetch_lobe_icon, fetch_openverse, fetch_stock, fetch_remote)) else 45
    return _run_script_json("query_assets.py", args, timeout=timeout)


def query_design_templates(
    query: Optional[str] = None,
    category: Optional[str] = None,
    ratio: Optional[str] = None,
    has_media: Optional[bool] = None,
    is_motion: Optional[bool] = None,
    include_remote: bool = False,
    top_k: int = 3,
) -> Dict[str, Any]:
    """Semantic retrieval over local (and optionally remote) master design templates + slot contracts."""
    from query_templates import query_templates as _query_templates

    return _query_templates(
        query=query,
        category=category,
        ratio=ratio,
        has_media=has_media,
        is_motion=is_motion,
        include_remote=include_remote,
        top_k=top_k,
    )


def list_atomic_blocks() -> Dict[str, Any]:
    """Return the 16 atomic block definitions and built-in multi-slide deck presets."""
    from .paths import SKILL_ROOT

    src_root = SKILL_ROOT / "templates_src"
    manifest = json.loads((src_root / "blocks" / "blocks_manifest.json").read_text(encoding="utf-8"))
    presets: Dict[str, Any] = {}
    examples_dir = src_root / "examples"
    if examples_dir.exists():
        for p in sorted(examples_dir.glob("*.json")):
            try:
                presets[p.stem] = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
    return {**manifest, "presets": presets}


def assemble_design_deck(
    spec: Any,
    out_path: Optional[str] = None,
    brand: Optional[str] = None,
    ratio: Optional[str] = None,
    run_audit: bool = False,
    export_pptx_path: Optional[str] = None,
    return_html: bool = False,
    web_asset_prefix: Optional[str] = None,
) -> Dict[str, Any]:
    """Assemble a multi-slide PPT / social carousel from declarative atomic blocks JSON."""
    from assemble_blocks import assemble_deck

    if isinstance(spec, str):
        raw_s = spec.strip()
        is_file = False
        if raw_s and not raw_s.startswith("{") and "\n" not in raw_s and len(raw_s) < 512:
            cand = Path(raw_s).expanduser()
            try:
                is_file = cand.exists() and cand.is_file()
            except OSError:
                is_file = False
        if is_file:
            parsed_spec = json.loads(cand.read_text(encoding="utf-8"))
        else:
            parsed_spec = json.loads(spec)
    elif isinstance(spec, dict):
        parsed_spec = dict(spec)
    else:
        raise ValueError("`spec` must be a dict, JSON string, or path to a JSON file.")

    if brand:
        parsed_spec["brand"] = brand
    if ratio:
        parsed_spec["ratio"] = ratio

    target_out = Path(out_path).expanduser().resolve() if out_path else None
    res = assemble_deck(
        parsed_spec,
        out_path=target_out,
        return_html=return_html,
        web_asset_prefix=web_asset_prefix,
    )

    if (run_audit or export_pptx_path) and target_out is not None:
        size_str = res["size"]
        if run_audit:
            res["audit"] = render_and_audit_static(
                html_path=str(target_out),
                size=size_str,
                scale=1.0,
                all_slides=True,
            )
        if export_pptx_path:
            res["pptx"] = export_editable_pptx(
                html_path=str(target_out),
                out_path=export_pptx_path,
                size=size_str,
            )

    return res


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
) -> Dict[str, Any]:
    args: List[str] = ["--name", name]
    if from_image:
        args += ["--from-image", from_image]
    elif hex_color:
        args += ["--hex", hex_color]
    else:
        raise ValueError("Provide either hex_color or from_image.")
    if mode:
        args += ["--mode", mode]
    if neutral_temp and neutral_temp != "auto":
        args += ["--neutral-temp", neutral_temp]
    if neutral_tint:
        args += ["--neutral-tint", neutral_tint]
    if accent_hex:
        args += ["--accent-hex", accent_hex]
    if font_style and font_style != "auto":
        args += ["--font-style", font_style]
    if bg_hex:
        args += ["--bg-hex", bg_hex]
    if ink_hex:
        args += ["--ink-hex", ink_hex]
    if monochrome:
        args.append("--monochrome")
    if style and style != "default":
        args += ["--style", style]
    if palette_extra:
        args += ["--palette-extra", palette_extra]
    if out_dir:
        args += ["--out-dir", out_dir]
    if no_preview:
        args.append("--no-preview")
    return _run_script_json("generate_brand.py", args, timeout=30)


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
) -> Dict[str, Any]:
    """In-process DOM + pixel audit, optional Auto-Fix, and PNG/PDF/PPTX export via persistent BrowserPool."""
    return audit_and_render(
        input_path=Path(html_path),
        size=size,
        scale=scale,
        brand=brand,
        query_string=query_string,
        export_formats=export_formats,
        out_dir=Path(out_dir) if out_dir else None,
        all_slides=all_slides,
        full_page=full_page,
        auto_fix=auto_fix,
        max_fix_rounds=max_fix_rounds,
        fixed_html_out=Path(fixed_html_out) if fixed_html_out else None,
        use_pool=True,
        layout_mode=layout_mode,
        click_selectors=click_selectors,
    )


def export_editable_pptx(
    html_path: str,
    out_path: str,
    size: str = "1920x1080",
    brand: Optional[str] = None,
    query_string: Optional[str] = None,
    single_slide: bool = False,
) -> Dict[str, Any]:
    """In-process HTML-to-editable-PPTX export via persistent BrowserPool."""
    w, h = parse_size(size)
    return export_html_to_pptx(
        input_path=Path(html_path),
        output_path=Path(out_path),
        width=w,
        height=h,
        brand=brand,
        query_string=query_string,
        all_slides=not single_slide,
    )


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
    prefix: Optional[str] = None,
) -> Dict[str, Any]:
    args: List[str] = [html_path, "--size", size, "--fps", str(fps)]
    if brand:
        args += ["--brand", brand]
    if srt_path:
        args += ["--srt", srt_path]
    if audio_path:
        args += ["--audio", audio_path]
    if mix_sfx:
        args.append("--mix-sfx")
    if bgm and bgm != "none":
        args += ["--bgm", bgm]
    if export_formats:
        args += ["--export", export_formats]
    if out_dir:
        args += ["--out-dir", out_dir]
    if prefix:
        args += ["--prefix", prefix]
    return _run_script_json("render_motion.py", args, timeout=240)


def build_voice_package(
    text: str,
    out_dir: str,
    voice: Optional[str] = None,
    rate: str = "+0%",
    shots: int = 3,
    prefix: str = "voice",
) -> Dict[str, Any]:
    """Synthesize narrated MP3 + exact SRT + breath-aligned TIMELINE_SPEC from plain text."""
    args: List[str] = ["--text", text, "--out-dir", out_dir, "--shots", str(shots), "--prefix", prefix, "--rate", rate]
    if voice:
        args += ["--voice", voice]
    return _run_script_json("build_voice_package.py", args, timeout=120)


def sync_srt_timeline(
    srt_input: str,
    fps: int = 30,
    shots: int = 3,
    lead_ms: int = 60,
    min_sfx_gap: float = 1.8,
) -> Dict[str, Any]:
    """In-process SRT/VTT/JSON voiceover alignment."""
    from sync_timeline_srt import build_timeline_spec, parse_srt_or_vtt

    is_srt_file = False
    if srt_input and "\n" not in srt_input and len(srt_input) < 512:
        candidate = Path(srt_input).expanduser()
        try:
            is_srt_file = candidate.exists() and candidate.is_file()
        except OSError:
            is_srt_file = False
    if is_srt_file:
        cues = parse_srt_or_vtt(candidate.resolve())
    else:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".srt", encoding="utf-8", delete=False) as tf:
            tf.write(srt_input)
            tmp_srt = Path(tf.name)
        try:
            cues = parse_srt_or_vtt(tmp_srt)
        finally:
            tmp_srt.unlink(missing_ok=True)
    return build_timeline_spec(
        cues=cues,
        fps=fps,
        num_shots=shots,
        lead_ms=lead_ms,
        min_sfx_gap=min_sfx_gap,
    )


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
    raw_readme: Optional[str] = None,
    provider: str = "smart-local",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """Global Developer Launch Engine (OG, 9-node Arch, Product Hunt 1270x760, Changelog 9:16, 5-slide PPTX/PDF, 4-card Carousel, ZIP)."""
    from .launch_kit import generate_launch_kit as _generate_launch_kit

    return _generate_launch_kit(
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
        raw_readme=raw_readme,
        provider=provider,
        api_key=api_key,
        base_url=base_url,
        model=model,
    )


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
) -> Dict[str, Any]:
    """Convert Markdown into WeChat-compatible inline-style HTML + interactive preview + optional 750px long-image PNG + paired 2.35:1 cover."""
    from .wechat_article import render_wechat_article as _render_wechat_article

    return _render_wechat_article(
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
