"""Unified perceptual color & WCAG contrast math for `design_core`."""

from __future__ import annotations

import colorsys
import math
from typing import Optional, Sequence, Tuple

RGB = Tuple[float, float, float]


def parse_hex(hex_str: str) -> Tuple[int, int, int]:
    clean = (hex_str or "").strip().lstrip("#")
    if len(clean) == 3:
        clean = "".join(c * 2 for c in clean)
    if len(clean) != 6:
        raise ValueError(f"Invalid hex color: {hex_str!r}")
    return int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16)


def rgb_to_hex(rgb: RGB) -> str:
    r, g, b = (max(0, min(255, int(round(c)))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def rel_luminance(rgb: RGB) -> float:
    vals = []
    for c in rgb:
        v = max(0.0, min(255.0, float(c))) / 255.0
        vals.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def wcag_contrast_ratio(rgb1: RGB, rgb2: RGB) -> float:
    l1, l2 = rel_luminance(rgb1), rel_luminance(rgb2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def rgb_to_lab(rgb: RGB) -> Tuple[float, float, float]:
    def lin(c: float) -> float:
        v = max(0.0, min(255.0, float(c))) / 255.0
        return ((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92

    r, g, b = lin(rgb[0]), lin(rgb[1]), lin(rgb[2])
    x = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047
    y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    z = (r * 0.0193339 + g * 0.1191920 + b * 0.9503041) / 1.08883

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)

    fx, fy, fz = f(x), f(y), f(z)
    return 116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)


def delta_e_lab(rgb1: RGB, rgb2: RGB) -> float:
    l1, a1, b1 = rgb_to_lab(rgb1)
    l2, a2, b2 = rgb_to_lab(rgb2)
    return math.sqrt((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def rgb_to_hsl(rgb: RGB) -> Tuple[float, float, float]:
    r, g, b = (max(0.0, min(255.0, float(c))) / 255.0 for c in rgb)
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2.0
    d = mx - mn
    if d == 0.0:
        return 0.0, 0.0, l
    s = d / (2.0 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        h = ((g - b) / d + (6.0 if g < b else 0.0)) / 6.0
    elif mx == g:
        h = ((b - r) / d + 2.0) / 6.0
    else:
        h = ((r - g) / d + 4.0) / 6.0
    return h * 360.0, s, l


def hsl_to_rgb(h_deg: float, s: float, l: float) -> Tuple[int, int, int]:
    """Convert HSL (h in 0..360, s/l in 0..1) to 8-bit RGB."""
    h_n = (h_deg % 360.0) / 360.0
    s_n = max(0.0, min(1.0, float(s)))
    l_n = max(0.0, min(1.0, float(l)))
    r, g, b = colorsys.hls_to_rgb(h_n, l_n, s_n)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def hex_to_hsl(hex_str: str) -> Tuple[float, float, float]:
    """Convert hex color to HSL with h in 0..360 and s/l in 0..100."""
    h, s, l = rgb_to_hsl(parse_hex(hex_str))
    return h, s * 100.0, l * 100.0


def hsl_to_hex(h_deg: float, s_pct: float, l_pct: float) -> str:
    """Convert HSL (h in 0..360, s_pct/l_pct in 0..100) to #RRGGBB."""
    return rgb_to_hex(hsl_to_rgb(h_deg, s_pct / 100.0, l_pct / 100.0))


def rgba_str(hex_str: str, alpha: float) -> str:
    r, g, b = parse_hex(hex_str)
    return f"rgba({r}, {g}, {b}, {alpha:.2f})"


def hex_contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    return round(wcag_contrast_ratio(parse_hex(fg_hex), parse_hex(bg_hex)), 2)


def composite_rgba_over_hex(fg_hex: str, alpha: float, bg_hex: str) -> str:
    """Alpha-composite fg_hex at `alpha` over opaque bg_hex and return #RRGGBB."""
    fr, fg, fb = parse_hex(fg_hex)
    br, bg, bb = parse_hex(bg_hex)
    a = max(0.0, min(1.0, float(alpha)))
    return rgb_to_hex(
        (
            fr * a + br * (1.0 - a),
            fg * a + bg * (1.0 - a),
            fb * a + bb * (1.0 - a),
        )
    )


def ensure_wcag_contrast_multi(
    fg_hex: str,
    bg_hexes: Sequence[str],
    min_ratio: float = 5.0,
    prefer_lighter: Optional[bool] = None,
) -> Tuple[str, float]:
    """Iteratively adjust foreground lightness until WCAG contrast >= min_ratio against ALL backgrounds."""
    cur = rgb_to_hex(parse_hex(fg_hex))
    bgs = [rgb_to_hex(parse_hex(b)) for b in bg_hexes]
    if not bgs:
        return cur, 21.0
    min_r = min(hex_contrast_ratio(cur, b) for b in bgs)
    if min_r >= min_ratio:
        return cur, min_r

    h, s, l = hex_to_hsl(cur)
    avg_lum = sum(rel_luminance(parse_hex(b)) for b in bgs) / float(len(bgs))
    go_light = prefer_lighter if prefer_lighter is not None else (avg_lum < 0.35)

    for _ in range(48):
        l = min(98.5, l + 2.0) if go_light else max(3.5, l - 2.0)
        cand = hsl_to_hex(h, s, l)
        r_new = min(hex_contrast_ratio(cand, b) for b in bgs)
        if r_new >= min_ratio:
            return cand, r_new
        cur, min_r = cand, r_new
        if (go_light and l >= 98.5) or (not go_light and l <= 3.5):
            break
    return cur, min_r


def ensure_wcag_contrast(
    fg_hex: str,
    bg_hex: str,
    min_ratio: float = 4.6,
    prefer_lighter: Optional[bool] = None,
) -> Tuple[str, float]:
    """Iteratively adjust foreground lightness until WCAG contrast >= min_ratio."""
    cur = rgb_to_hex(parse_hex(fg_hex))
    ratio = hex_contrast_ratio(cur, bg_hex)
    if ratio >= min_ratio:
        return cur, ratio

    h, s, l = hex_to_hsl(cur)
    bg_lum = rel_luminance(parse_hex(bg_hex))
    go_light = prefer_lighter if prefer_lighter is not None else (bg_lum < 0.35)

    for _ in range(48):
        l = min(98.5, l + 2.0) if go_light else max(3.5, l - 2.0)
        cand = hsl_to_hex(h, s, l)
        r_new = hex_contrast_ratio(cand, bg_hex)
        if r_new >= min_ratio:
            return cand, r_new
        cur, ratio = cand, r_new
        if (go_light and l >= 98.5) or (not go_light and l <= 3.5):
            break
    return cur, ratio


def pick_high_contrast_ink(
    bg_hex: str,
    dark_ink: str = "#100F0C",
    light_ink: str = "#FFFFFF",
    min_ratio: float = 4.5,
) -> Tuple[str, float]:
    """Pick the highest-contrast foreground ink (`dark_ink` vs `light_ink`) over a vivid fill block."""
    dark_clean = rgb_to_hex(parse_hex(dark_ink))
    light_clean = rgb_to_hex(parse_hex(light_ink))
    r_dark = hex_contrast_ratio(dark_clean, bg_hex)
    r_light = hex_contrast_ratio(light_clean, bg_hex)
    if r_dark >= r_light:
        best_hex, best_ratio = dark_clean, r_dark
    else:
        best_hex, best_ratio = light_clean, r_light
    if best_ratio >= min_ratio:
        return best_hex, best_ratio
    # Fallback to pure black vs pure white if custom inks ever dip below min_ratio
    r_blk = hex_contrast_ratio("#000000", bg_hex)
    r_wht = hex_contrast_ratio("#FFFFFF", bg_hex)
    return ("#000000", r_blk) if r_blk >= r_wht else ("#FFFFFF", r_wht)


def derive_surface_pair(bg_hex: str, is_dark: bool) -> Tuple[str, str]:
    """Derive harmonized (bg_surface, bg_elevated) stops around a pinned `--bg-hex` canvas color."""
    clean_bg = rgb_to_hex(parse_hex(bg_hex))
    h, s, l = hex_to_hsl(clean_bg)
    if is_dark:
        surf = hsl_to_hex(h, min(32.0, s), min(24.0, l + 4.5))
        elev = hsl_to_hex(h, min(32.0, s), min(32.0, l + 9.5))
    else:
        surf = hsl_to_hex(h, max(0.0, s * 0.65), min(99.2, l + 3.2)) if l < 97.5 else "#FFFFFF"
        elev = hsl_to_hex(h, min(32.0, s * 1.05), max(78.0, l - 4.8))
    return surf, elev


def derive_ink_hierarchy(
    ink_hex: str,
    bg_canvas: str,
    bg_surface: str,
    is_dark: bool,
) -> Tuple[str, str, str]:
    """Pin `--text-primary` to `--ink-hex` (if WCAG AA compliant) and derive harmonized secondary/muted inks."""
    pinned = rgb_to_hex(parse_hex(ink_hex))
    min_r = min(hex_contrast_ratio(pinned, bg_canvas), hex_contrast_ratio(pinned, bg_surface))
    if min_r >= 4.5:
        text_primary = pinned
    else:
        text_primary, _ = ensure_wcag_contrast_multi(
            pinned, (bg_canvas, bg_surface), min_ratio=4.6, prefer_lighter=is_dark
        )

    ih, isat, il = hex_to_hsl(text_primary)
    if is_dark:
        sec_seed = hsl_to_hex(ih, max(2.0, isat * 0.85), max(68.0, il - 14.0))
        mut_seed = hsl_to_hex(ih, max(2.0, isat * 0.70), max(54.0, il - 26.0))
    else:
        sec_seed = hsl_to_hex(ih, max(2.0, isat * 0.85), min(42.0, il + 14.0))
        mut_seed = hsl_to_hex(ih, max(2.0, isat * 0.70), min(52.0, il + 24.0))

    text_secondary, _ = ensure_wcag_contrast_multi(
        sec_seed, (bg_canvas, bg_surface), min_ratio=5.5, prefer_lighter=is_dark
    )
    text_muted, _ = ensure_wcag_contrast_multi(
        mut_seed, (bg_canvas, bg_surface), min_ratio=4.6, prefer_lighter=is_dark
    )
    return text_primary, text_secondary, text_muted


def rotate_hue_toward(hue: float, targets: Tuple[float, ...], max_deg: float, factor: float) -> float:
    if max_deg <= 0.0 or factor <= 0.0:
        return hue % 360.0
    best_delta = 0.0
    best_dist = 999.0
    for t in targets:
        diff = ((t - hue + 540.0) % 360.0) - 180.0
        if abs(diff) < best_dist:
            best_dist = abs(diff)
            best_delta = diff
    shift = max(-max_deg, min(max_deg, best_delta * factor))
    return (hue + shift) % 360.0
