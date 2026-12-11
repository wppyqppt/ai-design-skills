"""Pixel-level background contrast sampling & AP-19 image-bleed auditing."""

from __future__ import annotations

import io
from typing import Any, Dict, List

import numpy as np
from PIL import Image

from ..color import delta_e_lab, wcag_contrast_ratio


FG_STROKE_RGB_TOL = 28.0
COMPACT_FG_STROKE_RGB_TOL = 36.0


def _trim_edge_noise_pixels(pixels: np.ndarray, low_pct: float = 15.0, high_pct: float = 85.0) -> np.ndarray:
    """Trim extreme luminance edge-noise outliers (e.g. 1px SVG borders / AA bleed at @1x)."""
    if len(pixels) < 12:
        return pixels
    lumas = 0.2126 * pixels[:, 0] + 0.7152 * pixels[:, 1] + 0.0722 * pixels[:, 2]
    lo = float(np.percentile(lumas, low_pct))
    hi = float(np.percentile(lumas, high_pct))
    trimmed = pixels[(lumas >= lo) & (lumas <= hi)]
    return trimmed if len(trimmed) >= 6 else pixels


def _composite_fg(
    fg_rgb: tuple[float, float, float],
    alpha: float,
    bg_rgb: tuple[float, float, float],
) -> tuple[float, float, float]:
    if alpha >= 0.995:
        return fg_rgb
    a = max(0.0, min(1.0, alpha))
    return (
        fg_rgb[0] * a + bg_rgb[0] * (1.0 - a),
        fg_rgb[1] * a + bg_rgb[1] * (1.0 - a),
        fg_rgb[2] * a + bg_rgb[2] * (1.0 - a),
    )


def _collect_ring_pixels(
    arr: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    pad_in: int,
    pad_out: int,
) -> np.ndarray:
    H, W, _ = arr.shape
    strips = []
    top_a, top_b = max(0, y0 - pad_out), max(0, y0 - pad_in)
    if top_b > top_a:
        strips.append(arr[top_a:top_b, x0:x1].reshape(-1, 3))
    bot_a, bot_b = min(H, y1 + pad_in), min(H, y1 + pad_out)
    if bot_b > bot_a:
        strips.append(arr[bot_a:bot_b, x0:x1].reshape(-1, 3))
    left_a, left_b = max(0, x0 - pad_out), max(0, x0 - pad_in)
    if left_b > left_a:
        strips.append(arr[y0:y1, left_a:left_b].reshape(-1, 3))
    right_a, right_b = min(W, x1 + pad_in), min(W, x1 + pad_out)
    if right_b > right_a:
        strips.append(arr[y0:y1, right_a:right_b].reshape(-1, 3))
    if not strips:
        return np.empty((0, 3), dtype=np.float32)
    return np.concatenate(strips, axis=0)


def _filter_fg_stroke_pixels(
    pixels: np.ndarray,
    fg_rgb: tuple[float, float, float],
    tol: float = FG_STROKE_RGB_TOL,
) -> np.ndarray:
    if len(pixels) == 0:
        return pixels
    fg_arr = np.array(fg_rgb, dtype=np.float32)
    dists = np.linalg.norm(pixels - fg_arr, axis=1)
    return pixels[dists > tol]


def run_pixel_level_audit(
    png_bytes: bytes,
    logical_w: int,
    logical_h: int,
    report: Dict[str, Any],
) -> None:
    text_samples = report.pop("_pixel_text_samples", [])
    img_samples = report.pop("_pixel_img_samples", [])
    if not text_samples and not img_samples:
        return

    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    H, W, _ = arr.shape
    vp = report.get("viewport", {})
    is_full_page = bool(vp.get("full_page"))
    dpr = float(vp.get("device_scale_factor") or (W / max(logical_w, 1)))
    if is_full_page and dpr > 0:
        # In full-page web mode, align document CSS coordinates directly with the full-page screenshot scale.
        # If Chromium capped screenshot height below scrollHeight, keep exact DPR scale and skip out-of-bounds rects.
        sx = dpr if abs((W / dpr) - logical_w) > 8.0 else (W / max(logical_w, 1))
        sy = dpr if abs((H / dpr) - logical_h) > 8.0 else (H / max(logical_h, 1))
    else:
        sx = W / max(logical_w, 1)
        sy = H / max(logical_h, 1)
    is_narrow_or_1x = (logical_w <= 1100) or (dpr <= 1.05) or (sx <= 1.05)

    pixel_contrast_checked = 0
    pixel_bleed_checked = 0

    for item in text_samples:
        if item.get("already_warned"):
            continue
        eff_opacity = float(item.get("effective_opacity", 1.0))
        if eff_opacity < 0.05 or item.get("hidden"):
            continue
        audit_role = str(item.get("audit_role") or "").strip().lower()
        if item.get("riso_overprint") or audit_role == "stamp":
            continue

        r = item["rect"]
        if r["top"] * sy >= H - 2 or r["left"] * sx >= W - 2 or r["bottom"] * sy <= 2 or r["right"] * sx <= 2:
            continue
        x0 = max(0, min(W - 1, int(round(r["left"] * sx))))
        y0 = max(0, min(H - 1, int(round(r["top"] * sy))))
        x1 = max(x0 + 1, min(W, int(round(r["right"] * sx))))
        y1 = max(y0 + 1, min(H, int(round(r["bottom"] * sy))))
        if (x1 - x0) < 4 or (y1 - y0) < 4:
            continue

        fg = (float(item["fg_rgb"][0]), float(item["fg_rgb"][1]), float(item["fg_rgb"][2]))
        fg_alpha = float(item.get("fg_alpha", 1.0))
        min_ratio = float(item["min_ratio"])
        font_size = float(item.get("font_size") or 0.0)
        logical_box_h = float(r["bottom"] - r["top"])
        is_large_display = font_size >= 60.0 or (font_size == 0.0 and logical_box_h >= 60.0)
        is_small_text = (0.0 < font_size < 14.0) or (logical_box_h < 14.0)
        is_compact_sample = (not is_large_display) and is_narrow_or_1x and is_small_text

        fg_tol = COMPACT_FG_STROKE_RGB_TOL if is_compact_sample else FG_STROKE_RGB_TOL
        min_px = 6 if is_compact_sample else 8

        if is_compact_sample:
            # At @1x or narrow thumbnail viewports with small (<14px) text, cap ring expansion
            # to 2-3px so sampling stays inside compact SVG nodes/cards rather than bleeding outside.
            inner_in = max(1, int(round(1 * sx)))
            inner_out = max(2, int(round(2 * sx)))
            outer_in = max(2, int(round(2 * sx)))
            outer_out = max(3, int(round(3 * sx)))
        else:
            inner_in = max(1, int(round(1 * sx)))
            inner_out = max(3, int(round(4 * sx)))
            outer_in = max(4, int(round(4 * sx)))
            outer_out = max(7, int(round(8 * sx)))

        outer_raw = _collect_ring_pixels(arr, x0, y0, x1, y1, outer_in, outer_out)
        outer_clean = _filter_fg_stroke_pixels(outer_raw, fg, tol=fg_tol)

        if is_large_display:
            # For >=60px bold display text (e.g. CJK headlines), prioritize the 4-8px outer ring
            # with foreground stroke pixels stripped so overhanging ink is never sampled as background.
            if len(outer_clean) >= min_px:
                bg_pixels = outer_clean
            else:
                inner_raw = _collect_ring_pixels(arr, x0, y0, x1, y1, inner_in, inner_out)
                combined_raw = (
                    np.concatenate([outer_raw, inner_raw], axis=0)
                    if len(inner_raw) > 0 and len(outer_raw) > 0
                    else (outer_raw if len(outer_raw) > 0 else inner_raw)
                )
                combined_clean = _filter_fg_stroke_pixels(combined_raw, fg, tol=fg_tol)
                bg_pixels = combined_clean if len(combined_clean) >= min_px else combined_raw
        else:
            inner_raw = _collect_ring_pixels(arr, x0, y0, x1, y1, inner_in, inner_out)
            inner_clean = _filter_fg_stroke_pixels(inner_raw, fg, tol=fg_tol)
            clean_thresh = 0.45 if is_compact_sample else 0.50
            # If the inner ring is heavily contaminated by foreground strokes, reference the outer ring instead.
            if len(inner_clean) >= min_px and (len(inner_raw) == 0 or len(inner_clean) / len(inner_raw) >= clean_thresh):
                bg_pixels = inner_clean
            elif len(outer_clean) >= min_px:
                bg_pixels = outer_clean
            else:
                combined_raw = (
                    np.concatenate([inner_raw, outer_raw], axis=0)
                    if len(inner_raw) > 0 and len(outer_raw) > 0
                    else (inner_raw if len(inner_raw) > 0 else outer_raw)
                )
                combined_clean = _filter_fg_stroke_pixels(combined_raw, fg, tol=fg_tol)
                bg_pixels = combined_clean if len(combined_clean) >= min_px else combined_raw

        if len(bg_pixels) < min_px:
            continue

        if is_compact_sample:
            bg_pixels = _trim_edge_noise_pixels(bg_pixels, low_pct=15.0, high_pct=85.0)

        pixel_contrast_checked += 1
        med = np.median(bg_pixels, axis=0)
        med_rgb = (float(med[0]), float(med[1]), float(med[2]))
        eff_fg_med = _composite_fg(fg, fg_alpha, med_rgb)
        med_ratio = wcag_contrast_ratio(eff_fg_med, med_rgb)

        lumas = 0.2126 * bg_pixels[:, 0] + 0.7152 * bg_pixels[:, 1] + 0.0722 * bg_pixels[:, 2]
        luma_std = float(np.std(lumas))
        fg_luma = 0.2126 * eff_fg_med[0] + 0.7152 * eff_fg_med[1] + 0.0722 * eff_fg_med[2]
        q_idx = int(np.argsort(lumas)[int(len(lumas) * (0.85 if fg_luma > 128 else 0.15))])
        ext = bg_pixels[q_idx]
        extreme_rgb = (float(ext[0]), float(ext[1]), float(ext[2]))
        eff_fg_ext = _composite_fg(fg, fg_alpha, extreme_rgb)
        extreme_ratio = wcag_contrast_ratio(eff_fg_ext, extreme_rgb)

        if med_ratio < min_ratio - 0.15:
            details: Dict[str, Any] = {
                "text": item["text"],
                "sampled_contrast_ratio": round(med_ratio, 2),
                "required_ratio": min_ratio,
                "fg_rgb": [int(round(c)) for c in eff_fg_med],
                "sampled_bg_rgb": [int(round(c)) for c in med_rgb],
            }
            if item.get("is_svg"):
                details["is_svg"] = True
            report["warnings"].append(
                {
                    "code": "PIXEL_LOW_CONTRAST",
                    "category": "pixel-audit",
                    "selector": item["selector"],
                    "_uid": item.get("_uid"),
                    "message": f"Sampled rendered background contrast {med_ratio:.2f}:1 is below WCAG AA {min_ratio}:1 (AP-01 / AP-02).",
                    "details": details,
                }
            )
        elif audit_role not in ("badge", "meta", "frame-tick", "crop-mark", "player-controls") and luma_std > 38.0 and extreme_ratio < min_ratio * 0.72:
            report["warnings"].append(
                {
                    "code": "PIXEL_HIGH_VARIANCE_BG",
                    "category": "pixel-audit",
                    "selector": item["selector"],
                    "_uid": item.get("_uid"),
                    "message": f"Text sits on high-variance background (std={luma_std:.1f}, hotspot contrast {extreme_ratio:.2f}:1). Strengthen directional scrim (AP-01).",
                    "details": {
                        "text": item["text"],
                        "hotspot_contrast_ratio": round(extreme_ratio, 2),
                        "bg_luma_std": round(luma_std, 1),
                        "hotspot_bg_rgb": [int(round(c)) for c in extreme_rgb],
                    },
                }
            )

    for img_item in img_samples:
        if img_item.get("has_protection"):
            continue
        r = img_item["rect"]
        x0 = max(0, min(W - 1, int(round(r["left"] * sx))))
        y0 = max(0, min(H - 1, int(round(r["top"] * sy))))
        x1 = max(x0 + 1, min(W, int(round(r["right"] * sx))))
        y1 = max(y0 + 1, min(H, int(round(r["bottom"] * sy))))
        if (x1 - x0) < 24 or (y1 - y0) < 24:
            continue

        pixel_bleed_checked += 1
        band = max(2, int(round(2 * sx)))
        gap = max(2, int(round(2 * sx)))
        edge_deltas: List[float] = []

        def _med_rgb(slice_arr) -> tuple:
            m = np.median(slice_arr, axis=0)
            return (float(m[0]), float(m[1]), float(m[2]))

        if y0 - gap - band >= 0 and y0 + gap + band < y1:
            out_s = arr[y0 - gap - band : y0 - gap, x0 + band : x1 - band].reshape(-1, 3)
            in_s = arr[y0 + gap : y0 + gap + band, x0 + band : x1 - band].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(delta_e_lab(_med_rgb(in_s), _med_rgb(out_s)))
        if y1 + gap + band <= H and y1 - gap - band > y0:
            out_s = arr[y1 + gap : y1 + gap + band, x0 + band : x1 - band].reshape(-1, 3)
            in_s = arr[y1 - gap - band : y1 - gap, x0 + band : x1 - band].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(delta_e_lab(_med_rgb(in_s), _med_rgb(out_s)))
        if x0 - gap - band >= 0 and x0 + gap + band < x1:
            out_s = arr[y0 + band : y1 - band, x0 - gap - band : x0 - gap].reshape(-1, 3)
            in_s = arr[y0 + band : y1 - band, x0 + gap : x0 + gap + band].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(delta_e_lab(_med_rgb(in_s), _med_rgb(out_s)))
        if x1 + gap + band <= W and x1 - gap - band > x0:
            out_s = arr[y0 + band : y1 - band, x1 + gap : x1 + gap + band].reshape(-1, 3)
            in_s = arr[y0 + band : y1 - band, x1 - gap - band : x1 - gap].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(delta_e_lab(_med_rgb(in_s), _med_rgb(out_s)))

        if edge_deltas:
            bleed_edges = sum(1 for d in edge_deltas if d < 6.5)
            mean_de = float(np.mean(edge_deltas))
            if bleed_edges >= 2 or mean_de < 5.0:
                report["warnings"].append(
                    {
                        "code": "AP19_IMAGE_BLEED",
                        "category": "pixel-audit",
                        "selector": img_item["selector"],
                        "_uid": img_item.get("_uid"),
                        "message": f"Image edges blend into surrounding background (mean ΔE={mean_de:.1f}, {bleed_edges}/{len(edge_deltas)} bleeding edges) without inset shadow/border (AP-19). Apply var(--img-bleed-ring).",
                        "details": {
                            "src": img_item["src"],
                            "mean_edge_delta_e": round(mean_de, 2),
                            "bleeding_edges": bleed_edges,
                        },
                    }
                )

    report["summary"]["pixel_contrast_checked"] = pixel_contrast_checked
    report["summary"]["pixel_bleed_checked"] = pixel_bleed_checked
    report["summary"]["warning_count"] = len(report["warnings"])
