"""Pixel-level background contrast sampling & AP-19 image-bleed auditing."""

from __future__ import annotations

import io
from typing import Any, Dict, List

import numpy as np
from PIL import Image

from ..color import delta_e_lab, wcag_contrast_ratio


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
    sx = W / max(logical_w, 1)
    sy = H / max(logical_h, 1)

    pixel_contrast_checked = 0
    pixel_bleed_checked = 0

    for item in text_samples:
        if item.get("already_warned"):
            continue
        r = item["rect"]
        x0 = max(0, min(W - 1, int(round(r["left"] * sx))))
        y0 = max(0, min(H - 1, int(round(r["top"] * sy))))
        x1 = max(x0 + 1, min(W, int(round(r["right"] * sx))))
        y1 = max(y0 + 1, min(H, int(round(r["bottom"] * sy))))
        if (x1 - x0) < 4 or (y1 - y0) < 4:
            continue

        fg = (float(item["fg_rgb"][0]), float(item["fg_rgb"][1]), float(item["fg_rgb"][2]))
        min_ratio = float(item["min_ratio"])

        pad_in = max(1, int(round(1 * sx)))
        pad_out = max(3, int(round(4 * sx)))
        ring_strips = []
        if y0 - pad_out >= 0 and y0 - pad_in > y0 - pad_out:
            ring_strips.append(arr[y0 - pad_out : y0 - pad_in, x0:x1].reshape(-1, 3))
        if y1 + pad_out <= H and y1 + pad_out > y1 + pad_in:
            ring_strips.append(arr[y1 + pad_in : y1 + pad_out, x0:x1].reshape(-1, 3))
        if x0 - pad_out >= 0 and x0 - pad_in > x0 - pad_out:
            ring_strips.append(arr[y0:y1, x0 - pad_out : x0 - pad_in].reshape(-1, 3))
        if x1 + pad_out <= W and x1 + pad_out > x1 + pad_in:
            ring_strips.append(arr[y0:y1, x1 + pad_in : x1 + pad_out].reshape(-1, 3))

        if not ring_strips:
            continue
        bg_pixels = np.concatenate(ring_strips, axis=0)
        if len(bg_pixels) < 8:
            continue

        pixel_contrast_checked += 1
        med = np.median(bg_pixels, axis=0)
        med_rgb = (float(med[0]), float(med[1]), float(med[2]))
        med_ratio = wcag_contrast_ratio(fg, med_rgb)

        lumas = 0.2126 * bg_pixels[:, 0] + 0.7152 * bg_pixels[:, 1] + 0.0722 * bg_pixels[:, 2]
        luma_std = float(np.std(lumas))
        fg_luma = 0.2126 * fg[0] + 0.7152 * fg[1] + 0.0722 * fg[2]
        q_idx = int(np.argsort(lumas)[int(len(lumas) * (0.85 if fg_luma > 128 else 0.15))])
        ext = bg_pixels[q_idx]
        extreme_rgb = (float(ext[0]), float(ext[1]), float(ext[2]))
        extreme_ratio = wcag_contrast_ratio(fg, extreme_rgb)

        if med_ratio < min_ratio - 0.15:
            report["warnings"].append(
                {
                    "code": "PIXEL_LOW_CONTRAST",
                    "category": "pixel-audit",
                    "selector": item["selector"],
                    "_uid": item.get("_uid"),
                    "message": f"Sampled rendered background contrast {med_ratio:.2f}:1 is below WCAG AA {min_ratio}:1 (AP-01 / AP-02).",
                    "details": {
                        "text": item["text"],
                        "sampled_contrast_ratio": round(med_ratio, 2),
                        "required_ratio": min_ratio,
                        "fg_rgb": [int(c) for c in fg],
                        "sampled_bg_rgb": [int(round(c)) for c in med_rgb],
                    },
                }
            )
        elif luma_std > 38.0 and extreme_ratio < min_ratio * 0.72:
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
