"""
HTML/CSS to Natively Editable PowerPoint (.pptx) Exporter in `design_core`.

Uses the shared persistent `BrowserPool` (or a caller-supplied Chromium browser)
and `design_core/js/extract_pptx.js` to reconstruct every slide layer-by-layer
with `python-pptx` (native editable textboxes, rounded shapes, OOXML alpha fills,
translucent linear-gradient scrims, and aspect-cropped images).
"""

from __future__ import annotations

import io
import math
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import unquote, urlparse

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

from ..browser import get_browser_pool
from ..js import load_js
from ..tokens import APPLY_BRAND_TOKENS_JS, load_brand_tokens


def _set_shape_fill_alpha(shape, alpha: float) -> None:
    if alpha >= 0.995:
        return
    solid_fill = shape._element.spPr.find(qn("a:solidFill"))
    if solid_fill is None:
        return
    srgb = solid_fill.find(qn("a:srgbClr"))
    if srgb is None:
        return
    for old in list(srgb.findall(qn("a:alpha"))):
        srgb.remove(old)
    alpha_el = OxmlElement("a:alpha")
    alpha_el.set("val", str(max(1000, min(100000, int(round(alpha * 100000))))))
    srgb.append(alpha_el)


def _set_line_alpha(shape, alpha: float) -> None:
    if alpha >= 0.995:
        return
    ln = shape._element.spPr.find(qn("a:ln"))
    if ln is None:
        return
    solid_fill = ln.find(qn("a:solidFill"))
    if solid_fill is None:
        return
    srgb = solid_fill.find(qn("a:srgbClr"))
    if srgb is None:
        return
    alpha_el = OxmlElement("a:alpha")
    alpha_el.set("val", str(max(1000, min(100000, int(round(alpha * 100000))))))
    srgb.append(alpha_el)


def _render_gradient_png(width_px: int, height_px: int, angle_deg: float, stops: List[Dict[str, Any]]) -> bytes:
    w = max(8, min(960, int(round(width_px / 2))))
    h = max(8, min(540, int(round(height_px / 2))))
    rad = math.radians(angle_deg)
    dx = math.sin(rad)
    dy = -math.cos(rad)

    xs = np.linspace(-0.5, 0.5, w, dtype=np.float32)
    ys = np.linspace(-0.5, 0.5, h, dtype=np.float32)
    gx, gy = np.meshgrid(xs, ys)
    proj = gx * dx + gy * dy
    pmin, pmax = float(proj.min()), float(proj.max())
    t = (proj - pmin) / max(pmax - pmin, 1e-6)

    sorted_stops = sorted(stops, key=lambda s: float(s["pct"]))
    pcts = np.array([float(s["pct"]) for s in sorted_stops], dtype=np.float32)
    r_vals = np.array([float(s["rgba"][0]) for s in sorted_stops], dtype=np.float32)
    g_vals = np.array([float(s["rgba"][1]) for s in sorted_stops], dtype=np.float32)
    b_vals = np.array([float(s["rgba"][2]) for s in sorted_stops], dtype=np.float32)
    a_vals = np.array([float(s["rgba"][3]) * 255.0 for s in sorted_stops], dtype=np.float32)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = np.clip(np.interp(t, pcts, r_vals), 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(np.interp(t, pcts, g_vals), 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip(np.interp(t, pcts, b_vals), 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(np.interp(t, pcts, a_vals), 0, 255).astype(np.uint8)

    buf = io.BytesIO()
    Image.fromarray(out, mode="RGBA").save(buf, format="PNG")
    return buf.getvalue()


def _prepare_image_bytes(src: str, target_w: int, target_h: int, object_fit: str) -> Optional[bytes]:
    parsed = urlparse(src)
    if parsed.scheme != "file":
        return None
    local_path = Path(unquote(parsed.path))
    if not local_path.exists():
        return None

    im = Image.open(local_path).convert("RGBA")
    iw, ih = im.size
    tw = max(16, int(round(target_w)))
    th = max(16, int(round(target_h)))

    if object_fit == "cover" and iw > 0 and ih > 0:
        src_ratio = iw / ih
        dst_ratio = tw / th
        if src_ratio > dst_ratio:
            new_w = int(round(ih * dst_ratio))
            x0 = max(0, (iw - new_w) // 2)
            im = im.crop((x0, 0, x0 + new_w, ih))
        else:
            new_h = int(round(iw / dst_ratio))
            y0 = max(0, (ih - new_h) // 2)
            im = im.crop((0, y0, iw, y0 + new_h))

    if max(im.size) > 1920:
        im.thumbnail((1920, 1920), Image.Resampling.LANCZOS)

    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def _align_enum(align_str: str):
    a = (align_str or "left").lower()
    if a == "center":
        return PP_ALIGN.CENTER
    if a in ("right", "end"):
        return PP_ALIGN.RIGHT
    if a == "justify":
        return PP_ALIGN.JUSTIFY
    return PP_ALIGN.LEFT


def export_html_to_pptx(
    input_path: Path,
    output_path: Path,
    width: int = 1920,
    height: int = 1080,
    brand: Optional[str] = None,
    query_string: Optional[str] = None,
    all_slides: bool = True,
    timeout_ms: int = 15000,
    browser=None,
) -> Dict[str, Any]:
    input_path = Path(input_path).expanduser().resolve()
    output_path = Path(output_path).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    brand_tokens = load_brand_tokens(brand)

    slide_w_in = 13.333333
    slide_h_in = slide_w_in * (height / max(width, 1))
    px_to_in_x = slide_w_in / max(width, 1)
    px_to_in_y = slide_h_in / max(height, 1)
    px_to_pt = (slide_h_in * 72.0) / max(height, 1)

    prs = Presentation()
    prs.slide_width = Inches(slide_w_in)
    prs.slide_height = Inches(slide_h_in)
    blank_layout = prs.slide_layouts[6]

    slide_summaries: List[Dict[str, Any]] = []
    total_textboxes = 0
    total_shapes = 0
    total_images = 0
    extract_js = load_js("extract_pptx.js")

    def _run_with_browser(br) -> None:
        nonlocal total_textboxes, total_shapes, total_images
        slide_ids: List[Optional[str]] = [None]
        if all_slides:
            probe_ctx = br.new_context(viewport={"width": width, "height": height})
            probe_page = probe_ctx.new_page()
            probe_page.goto(input_path.as_uri(), wait_until="domcontentloaded", timeout=timeout_ms)
            found = probe_page.evaluate(
                "() => Array.from(document.querySelectorAll('.slide-page[data-slide]')).map((el) => el.getAttribute('data-slide'))"
            )
            probe_ctx.close()
            if found:
                slide_ids = found

        for idx, slide_id in enumerate(slide_ids, start=1):
            ctx = br.new_context(viewport={"width": width, "height": height}, device_scale_factor=2.0)
            page = ctx.new_page()
            qs = query_string
            if slide_id is not None:
                qs = f"{qs}&slide={slide_id}" if qs else f"slide={slide_id}"
            url = input_path.as_uri() + (f"?{qs.lstrip('?')}" if qs else "")
            page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            try:
                page.wait_for_load_state("networkidle", timeout=min(timeout_ms, 5000))
            except Exception:
                pass

            if brand_tokens is not None:
                page.evaluate(APPLY_BRAND_TOKENS_JS, brand_tokens)

            page.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve())")
            page.wait_for_timeout(100)

            extracted: Dict[str, Any] = page.evaluate(
                extract_js, {"viewportW": width, "viewportH": height}
            )

            svg_pngs: Dict[str, bytes] = {}
            for it in extracted["items"]:
                if it["kind"] == "svg":
                    sid = it["svg_id"]
                    try:
                        loc = page.locator(f'[data-pptx-svg="{sid}"]').first
                        svg_pngs[sid] = loc.screenshot(type="png", omit_background=True)
                    except Exception:
                        pass

            ctx.close()

            slide = prs.slides.add_slide(blank_layout)
            bg_rgb = extracted["root_bg"]
            bg_fill = slide.background.fill
            bg_fill.solid()
            bg_fill.fore_color.rgb = RGBColor(int(bg_rgb[0]), int(bg_rgb[1]), int(bg_rgb[2]))

            items = sorted(extracted["items"], key=lambda it: (it.get("z", 0), it.get("order", 0)))
            s_text = s_shapes = s_images = 0

            for it in items:
                r = it["rect"]
                left = Inches(max(0.0, r["left"] * px_to_in_x))
                top = Inches(max(0.0, r["top"] * px_to_in_y))
                w_in = max(0.02, r["width"] * px_to_in_x)
                h_in = max(0.02, r["height"] * px_to_in_y)
                if r["left"] * px_to_in_x + w_in > slide_w_in + 0.25:
                    w_in = max(0.05, slide_w_in - max(0.0, r["left"] * px_to_in_x))
                width_emu = Inches(w_in)
                height_emu = Inches(h_in)

                kind = it["kind"]
                if kind == "image":
                    img_bytes = _prepare_image_bytes(
                        it["src"], r["width"], r["height"], it.get("object_fit", "cover")
                    )
                    if img_bytes:
                        slide.shapes.add_picture(
                            io.BytesIO(img_bytes), left, top, width=width_emu, height=height_emu
                        )
                        s_images += 1
                elif kind == "gradient":
                    grad_bytes = _render_gradient_png(
                        r["width"], r["height"], it["angle"], it["stops"]
                    )
                    slide.shapes.add_picture(
                        io.BytesIO(grad_bytes), left, top, width=width_emu, height=height_emu
                    )
                    s_images += 1
                elif kind == "svg":
                    png_data = svg_pngs.get(it["svg_id"])
                    if png_data:
                        slide.shapes.add_picture(
                            io.BytesIO(png_data), left, top, width=width_emu, height=height_emu
                        )
                        s_images += 1
                elif kind == "shape":
                    br_px = float(it.get("border_radius", 0.0))
                    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if br_px >= 3.0 else MSO_SHAPE.RECTANGLE
                    shp = slide.shapes.add_shape(shape_type, left, top, width_emu, height_emu)
                    if shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
                        min_dim = max(1.0, min(r["width"], r["height"]))
                        try:
                            shp.adjustments[0] = min(0.5, max(0.02, br_px / min_dim))
                        except Exception:
                            pass
                    fill_rgba = it.get("fill_rgba")
                    if fill_rgba and fill_rgba[3] > 0.03:
                        shp.fill.solid()
                        shp.fill.fore_color.rgb = RGBColor(
                            int(fill_rgba[0]), int(fill_rgba[1]), int(fill_rgba[2])
                        )
                        _set_shape_fill_alpha(shp, float(fill_rgba[3]))
                    else:
                        shp.fill.background()

                    border_rgba = it.get("border_rgba")
                    bw = float(it.get("border_width", 0.0))
                    if border_rgba and bw >= 0.5:
                        shp.line.color.rgb = RGBColor(
                            int(border_rgba[0]), int(border_rgba[1]), int(border_rgba[2])
                        )
                        shp.line.width = Pt(max(0.5, bw * px_to_pt))
                        _set_line_alpha(shp, float(border_rgba[3]))
                    else:
                        shp.line.fill.background()
                    s_shapes += 1
                elif kind == "text":
                    tb = slide.shapes.add_textbox(left, top, width_emu, height_emu)
                    tf = tb.text_frame
                    tf.word_wrap = True
                    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                    tf.vertical_anchor = MSO_ANCHOR.TOP

                    for line_idx, line_str in enumerate(it["text"].split("\n")):
                        p_obj = tf.paragraphs[0] if line_idx == 0 else tf.add_paragraph()
                        p_obj.alignment = _align_enum(it.get("align", "left"))
                        p_obj.line_spacing = float(it.get("line_spacing", 1.25))
                        run = p_obj.add_run()
                        run.text = line_str
                        run.font.name = it.get("font_family") or "Inter"
                        run.font.size = Pt(
                            max(6.0, round(float(it["font_size_px"]) * px_to_pt, 1))
                        )
                        run.font.bold = bool(it.get("bold", False))
                        run.font.italic = bool(it.get("italic", False))
                        c = it.get("color", [248, 250, 252])
                        run.font.color.rgb = RGBColor(int(c[0]), int(c[1]), int(c[2]))
                    s_text += 1

            total_textboxes += s_text
            total_shapes += s_shapes
            total_images += s_images
            slide_summaries.append(
                {
                    "slide_index": idx,
                    "slide_id": slide_id or str(idx),
                    "editable_textboxes": s_text,
                    "native_shapes": s_shapes,
                    "images_and_vectors": s_images,
                }
            )

    if browser is not None:
        _run_with_browser(browser)
    else:
        get_browser_pool().run(_run_with_browser)

    prs.save(str(output_path))
    return {
        "status": "PASS",
        "input": str(input_path),
        "pptx_path": str(output_path),
        "brand_override": brand,
        "viewport": f"{width}x{height}",
        "slide_dimensions_in": {"width": round(slide_w_in, 3), "height": round(slide_h_in, 3)},
        "slides_exported": len(slide_summaries),
        "total_editable_textboxes": total_textboxes,
        "total_native_shapes": total_shapes,
        "total_images_and_vectors": total_images,
        "slides": slide_summaries,
    }
