#!/usr/bin/env python3
"""
Asset-Driven Designer — M11: HTML/CSS to Natively Editable PowerPoint (.pptx) Exporter.

Uses Playwright Chromium to extract exact computed layout geometry, typography,
card shapes, translucent glass/scrim layers, raster images, and inline SVG graphics,
then reconstructs each slide layer-by-layer with `python-pptx` so every heading,
metric, caption, card, and image remains natively editable in PowerPoint / Keynote / WPS.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote, urlparse

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

SKILL_ROOT = Path(__file__).resolve().parent.parent


def parse_size(size_str: str) -> Tuple[int, int]:
    m = re.fullmatch(r"\s*(\d+)\s*[xX×]\s*(\d+)\s*", size_str)
    if not m:
        raise ValueError(f"Invalid size '{size_str}'. Expected WxH (e.g. 1920x1080).")
    return int(m.group(1)), int(m.group(2))


def load_brand_tokens(brand_arg: Optional[str]) -> Optional[Dict[str, Any]]:
    if not brand_arg:
        return None
    candidate = Path(brand_arg).expanduser()
    if not candidate.exists():
        name = brand_arg if brand_arg.endswith(".json") else f"{brand_arg}.json"
        candidate = SKILL_ROOT / "brands" / name
    if not candidate.exists():
        raise FileNotFoundError(f"Brand token file not found: {brand_arg}")
    return json.loads(candidate.read_text(encoding="utf-8"))


EXTRACT_SLIDE_JS = r"""
({ viewportW, viewportH }) => {
  const parseRgba = (str) => {
    if (!str || str === 'transparent') return [0, 0, 0, 0];
    const m = str.match(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)/);
    if (!m) return null;
    return [
      Math.round(parseFloat(m[1])),
      Math.round(parseFloat(m[2])),
      Math.round(parseFloat(m[3])),
      m[4] !== undefined ? parseFloat(m[4]) : 1.0,
    ];
  };

  const isVisible = (el) => {
    if (!el || el.nodeType !== 1) return false;
    const cs = window.getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) <= 0.01) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0.5 && r.height > 0.5;
  };

  const inViewport = (r) =>
    r.right > 1 && r.left < viewportW - 1 && r.bottom > 1 && r.top < viewportH - 1;

  const rootBg = (() => {
    const activeSlide = document.querySelector('.slide-page.is-active') || document.querySelector('.slide-page') || document.body;
    for (const cand of [activeSlide, document.body, document.documentElement]) {
      if (!cand) continue;
      const rgba = parseRgba(window.getComputedStyle(cand).backgroundColor);
      if (rgba && rgba[3] > 0.5) return rgba.slice(0, 3);
    }
    return [7, 11, 20];
  })();

  const items = [];
  let svgCounter = 0;

  const walk = (el, depth) => {
    if (!isVisible(el)) return;
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'META', 'LINK', 'HEAD', 'TITLE'].includes(el.tagName)) return;
    const isAriaHidden = el.getAttribute('aria-hidden') === 'true';

    const r = el.getBoundingClientRect();
    const cs = window.getComputedStyle(el);
    const zRaw = parseInt(cs.zIndex, 10);
    const zIndex = Number.isNaN(zRaw) ? 0 : zRaw;

    // 1. Inline SVG graphics (icons, charts, diagram connectors)
    if (el.tagName.toLowerCase() === 'svg') {
      if (inViewport(r) && r.width >= 6 && r.height >= 6) {
        const sid = `pptx-svg-${svgCounter++}`;
        el.setAttribute('data-pptx-svg', sid);
        items.push({
          kind: 'svg',
          svg_id: sid,
          z: zIndex,
          order: items.length,
          rect: { left: r.left, top: r.top, width: r.width, height: r.height },
        });
      }
      return; // Do not descend into SVG internals
    }

    // 2. Raster images
    if (el.tagName === 'IMG') {
      if (inViewport(r) && el.complete && el.naturalWidth > 0) {
        items.push({
          kind: 'image',
          src: el.currentSrc || el.getAttribute('src') || '',
          object_fit: cs.objectFit || 'cover',
          border_radius: parseFloat(cs.borderRadius) || 0,
          opacity: parseFloat(cs.opacity) || 1.0,
          z: zIndex,
          order: items.length,
          rect: { left: r.left, top: r.top, width: r.width, height: r.height },
        });
      }
      return;
    }

    // 3. Container / card / pill / scrim / divider shape
    const isRootContainer = el === document.documentElement || el === document.body || el.classList.contains('slide-page') || el.classList.contains('deck-wrapper');
    if (!isRootContainer && inViewport(r)) {
      const bg = parseRgba(cs.backgroundColor);
      const hasSolidBg = bg && bg[3] > 0.03;
      const bgImg = cs.backgroundImage || 'none';
      const hasGradient = bgImg.includes('gradient(');
      const bwTop = parseFloat(cs.borderTopWidth) || 0;
      const bwLeft = parseFloat(cs.borderLeftWidth) || 0;
      const bwAll = Math.max(bwTop, parseFloat(cs.borderRightWidth) || 0, parseFloat(cs.borderBottomWidth) || 0, bwLeft);
      const borderRgba = parseRgba(cs.borderTopColor) || parseRgba(cs.borderLeftColor);
      const hasBorder = bwAll >= 0.75 && borderRgba && borderRgba[3] > 0.04;

      if (hasGradient) {
        // Parse gradient stops for faithful translucent gradient overlay
        const degMatch = bgImg.match(/linear-gradient\(\s*([\d.]+)deg/i);
        const angle = degMatch ? parseFloat(degMatch[1]) : 180;
        const stopMatches = [...bgImg.matchAll(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)(?:\s+([\d.]+)%)?/g)];
        const stops = stopMatches.map((m, i) => ({
          rgba: [
            Math.round(parseFloat(m[1])),
            Math.round(parseFloat(m[2])),
            Math.round(parseFloat(m[3])),
            m[4] !== undefined ? parseFloat(m[4]) : 1.0,
          ],
          pct: m[5] !== undefined ? parseFloat(m[5]) / 100.0 : (stopMatches.length > 1 ? i / (stopMatches.length - 1) : 0),
        }));
        if (stops.length >= 2) {
          items.push({
            kind: 'gradient',
            angle,
            stops,
            border_radius: parseFloat(cs.borderRadius) || 0,
            z: zIndex,
            order: items.length,
            rect: { left: r.left, top: r.top, width: r.width, height: r.height },
          });
        }
      } else if (hasSolidBg || hasBorder) {
        // Detect thin horizontal/vertical divider border-only elements
        const isTopBorderOnly = !hasSolidBg && bwTop >= 0.75 && (parseFloat(cs.borderBottomWidth) || 0) < 0.5 && (parseFloat(cs.borderLeftWidth) || 0) < 0.5 && (parseFloat(cs.borderRightWidth) || 0) < 0.5;
        if (isTopBorderOnly) {
          items.push({
            kind: 'shape',
            fill_rgba: borderRgba,
            border_rgba: null,
            border_width: 0,
            border_radius: 0,
            z: zIndex,
            order: items.length,
            rect: { left: r.left, top: r.top, width: r.width, height: Math.max(1.5, bwTop) },
          });
        } else {
          items.push({
            kind: 'shape',
            fill_rgba: hasSolidBg ? bg : null,
            border_rgba: hasBorder ? borderRgba : null,
            border_width: hasBorder ? bwAll : 0,
            border_radius: parseFloat(cs.borderRadius) || 0,
            z: zIndex,
            order: items.length,
            rect: { left: r.left, top: r.top, width: r.width, height: r.height },
          });
        }
      }
    }

    // 4. Direct text extraction (only elements owning non-empty text nodes)
    const textParts = [];
    for (const node of el.childNodes) {
      if (node.nodeType === 3) {
        const txt = node.textContent.replace(/\s+/g, ' ');
        if (txt.trim()) textParts.push(txt);
      } else if (node.nodeType === 1 && node.tagName === 'BR') {
        textParts.push('\n');
      }
    }
    const directText = isAriaHidden ? '' : textParts.join('').trim();
    if (directText && inViewport(r)) {
      const range = document.createRange();
      range.selectNodeContents(el);
      const tRect = range.getBoundingClientRect();
      // Use element content box for multi-line wrapping fidelity, fallback to range rect
      const padL = parseFloat(cs.paddingLeft) || 0;
      const padR = parseFloat(cs.paddingRight) || 0;
      const padT = parseFloat(cs.paddingTop) || 0;
      const padB = parseFloat(cs.paddingBottom) || 0;
      const contentBox = {
        left: r.left + padL,
        top: r.top + padT,
        width: Math.max(tRect.width + 6, r.width - padL - padR + 4),
        height: Math.max(tRect.height + 4, r.height - padT - padB + 4),
      };
      // If element also has child elements (e.g. icon + text inside flex pill), prefer tight text range
      const hasElementChildren = Array.from(el.children).some((c) => c.tagName !== 'BR');
      const finalRect = hasElementChildren && tRect.width > 0
        ? { left: tRect.left - 1, top: tRect.top - 1, width: tRect.width + 8, height: tRect.height + 4 }
        : contentBox;

      const fgRgba = parseRgba(cs.color) || [248, 250, 252, 1.0];
      const fontSize = parseFloat(cs.fontSize) || 16;
      const fontWeight = parseInt(cs.fontWeight, 10) || 400;
      const lineHeightPx = parseFloat(cs.lineHeight);
      const lineSpacing = (!Number.isNaN(lineHeightPx) && fontSize > 0) ? lineHeightPx / fontSize : 1.25;
      const primaryFont = (cs.fontFamily || 'Inter').split(',')[0].replace(/['"]/g, '').trim() || 'Inter';
      let renderedText = directText;
      if (cs.textTransform === 'uppercase') renderedText = renderedText.toUpperCase();
      else if (cs.textTransform === 'lowercase') renderedText = renderedText.toLowerCase();

      items.push({
        kind: 'text',
        text: renderedText,
        color: fgRgba.slice(0, 3),
        font_family: primaryFont,
        font_size_px: fontSize,
        bold: fontWeight >= 600,
        italic: cs.fontStyle === 'italic',
        align: cs.textAlign || 'left',
        line_spacing: Math.max(0.95, Math.min(2.2, lineSpacing)),
        z: zIndex + 100, // Keep text cleanly above card/scrim layers
        order: items.length,
        rect: finalRect,
      });
    }

    for (const child of el.children) {
      walk(child, depth + 1);
    }
  };

  const scope = document.querySelector('.slide-page.is-active') || document.body;
  walk(scope, 0);

  return {
    root_bg: rootBg,
    viewport: { width: viewportW, height: viewportH },
    items,
  };
}
"""


def _set_shape_fill_alpha(shape, alpha: float) -> None:
    """Apply OOXML fill opacity (`0.0..1.0`) to a solid-filled pptx shape."""
    if alpha >= 0.995:
        return
    sp_pr = shape._element.spPr
    solid_fill = sp_pr.find(qn("a:solidFill"))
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
    """Synthesize a crisp linear-gradient RGBA PNG for translucent scrims / gradient cards."""
    w = max(8, min(960, int(round(width_px / 2))))
    h = max(8, min(540, int(round(height_px / 2))))
    rad = math.radians(angle_deg)
    # CSS linear-gradient: 0deg = bottom->top, 90deg = left->right, 180deg = top->bottom
    dx = math.sin(rad)
    dy = -math.cos(rad)

    import numpy as np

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
    """Load local image and apply CSS `object-fit: cover` crop so PPTX never stretches it."""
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

    max_dim = 1920
    if max(im.size) > max_dim:
        im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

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
    input_path = input_path.expanduser().resolve()
    output_path = output_path.expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    brand_tokens = load_brand_tokens(brand)

    # Standard PowerPoint widescreen width = 13.3333 in; scale height proportionally
    slide_w_in = 13.333333
    slide_h_in = slide_w_in * (height / max(width, 1))
    px_to_in_x = slide_w_in / max(width, 1)
    px_to_in_y = slide_h_in / max(height, 1)
    # 1 inch = 72 pt -> exact typographic scale factor from viewport CSS px to PPTX pt
    px_to_pt = (slide_h_in * 72.0) / max(height, 1)

    prs = Presentation()
    prs.slide_width = Inches(slide_w_in)
    prs.slide_height = Inches(slide_h_in)
    blank_layout = prs.slide_layouts[6]

    slide_summaries: List[Dict[str, Any]] = []
    total_textboxes = 0
    total_shapes = 0
    total_images = 0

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
                page.evaluate(
                    """(tokens) => {
                        if (typeof window.applyBrandTokens === 'function') {
                            window.applyBrandTokens(tokens);
                        } else {
                            const vars = tokens.css_variables || tokens;
                            Object.entries(vars).forEach(([k, v]) => {
                                if (k.startsWith('--')) document.documentElement.style.setProperty(k, String(v));
                            });
                        }
                    }""",
                    brand_tokens,
                )

            page.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve())")
            page.wait_for_timeout(120)

            extracted: Dict[str, Any] = page.evaluate(
                EXTRACT_SLIDE_JS,
                {"viewportW": width, "viewportH": height},
            )

            # Capture transparent PNGs for inline SVGs while page is open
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

            # Sort items cleanly by z-index then DOM order
            items = sorted(extracted["items"], key=lambda it: (it.get("z", 0), it.get("order", 0)))

            s_text = 0
            s_shapes = 0
            s_images = 0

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
                    img_bytes = _prepare_image_bytes(it["src"], r["width"], r["height"], it.get("object_fit", "cover"))
                    if img_bytes:
                        slide.shapes.add_picture(io.BytesIO(img_bytes), left, top, width=width_emu, height=height_emu)
                        s_images += 1
                elif kind == "gradient":
                    grad_bytes = _render_gradient_png(r["width"], r["height"], it["angle"], it["stops"])
                    slide.shapes.add_picture(io.BytesIO(grad_bytes), left, top, width=width_emu, height=height_emu)
                    s_images += 1
                elif kind == "svg":
                    png_data = svg_pngs.get(it["svg_id"])
                    if png_data:
                        slide.shapes.add_picture(io.BytesIO(png_data), left, top, width=width_emu, height=height_emu)
                        s_images += 1
                elif kind == "shape":
                    br_px = float(it.get("border_radius", 0.0))
                    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if br_px >= 3.0 else MSO_SHAPE.RECTANGLE
                    shp = slide.shapes.add_shape(shape_type, left, top, width_emu, height_emu)
                    if shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
                        min_dim = max(1.0, min(r["width"], r["height"]))
                        adj = min(0.5, max(0.02, br_px / min_dim))
                        try:
                            shp.adjustments[0] = adj
                        except Exception:
                            pass
                    fill_rgba = it.get("fill_rgba")
                    if fill_rgba and fill_rgba[3] > 0.03:
                        shp.fill.solid()
                        shp.fill.fore_color.rgb = RGBColor(int(fill_rgba[0]), int(fill_rgba[1]), int(fill_rgba[2]))
                        _set_shape_fill_alpha(shp, float(fill_rgba[3]))
                    else:
                        shp.fill.background()

                    border_rgba = it.get("border_rgba")
                    bw = float(it.get("border_width", 0.0))
                    if border_rgba and bw >= 0.5:
                        shp.line.color.rgb = RGBColor(int(border_rgba[0]), int(border_rgba[1]), int(border_rgba[2]))
                        shp.line.width = Pt(max(0.5, bw * px_to_pt))
                        _set_line_alpha(shp, float(border_rgba[3]))
                    else:
                        shp.line.fill.background()
                    s_shapes += 1
                elif kind == "text":
                    tb = slide.shapes.add_textbox(left, top, width_emu, height_emu)
                    tf = tb.text_frame
                    tf.word_wrap = True
                    tf.margin_left = 0
                    tf.margin_right = 0
                    tf.margin_top = 0
                    tf.margin_bottom = 0
                    tf.vertical_anchor = MSO_ANCHOR.TOP

                    lines = it["text"].split("\n")
                    for line_idx, line_str in enumerate(lines):
                        p_obj = tf.paragraphs[0] if line_idx == 0 else tf.add_paragraph()
                        p_obj.alignment = _align_enum(it.get("align", "left"))
                        p_obj.line_spacing = float(it.get("line_spacing", 1.25))
                        run = p_obj.add_run()
                        run.text = line_str
                        run.font.name = it.get("font_family") or "Inter"
                        run.font.size = Pt(max(6.0, round(float(it["font_size_px"]) * px_to_pt, 1)))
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
        with sync_playwright() as p:
            try:
                owned_browser = p.chromium.launch(headless=True)
            except Exception:
                owned_browser = p.chromium.launch(channel="chromium", headless=True)
            try:
                _run_with_browser(owned_browser)
            finally:
                owned_browser.close()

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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export HTML/CSS design or multi-slide deck into a natively editable PowerPoint (.pptx) file."
    )
    parser.add_argument("input", type=Path, help="Path to HTML design/slide-deck file")
    parser.add_argument("--out", type=Path, default=None, help="Output .pptx path (default: <input_dir>/exports/<stem>.pptx)")
    parser.add_argument("--size", type=str, default="1920x1080", help="Logical viewport WxH (default: 1920x1080)")
    parser.add_argument("--brand", type=str, default=None, help="Optional brand preset name or JSON path")
    parser.add_argument("--query-string", type=str, default=None, help="Optional URL query string")
    parser.add_argument("--single-slide", action="store_true", help="Export only the single active viewport instead of iterating .slide-page[data-slide]")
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
