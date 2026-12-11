"""Shared Brand Token loading, listing, and runtime injection helpers."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import color as color_math
from .paths import BRANDS_DIR

VALID_NEUTRAL_TEMPS = ("auto", "warm", "paper", "cool", "stone", "graphite")
VALID_NEUTRAL_TINTS = ("none", "low", "medium")
LOW_SAT_PROTECTION_THRESHOLD = 20.0

MULTI_SIZE_PRESETS: Dict[str, Tuple[int, int]] = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "3:4": (1200, 1600),
    "4:3": (1600, 1200),
    "1:1": (1440, 1440),
}

APPLY_BRAND_TOKENS_JS = """(tokens) => {
    if (typeof window.applyBrandTokens === 'function') {
        window.applyBrandTokens(tokens);
    } else {
        const vars = (tokens && tokens.css_variables) ? tokens.css_variables : (tokens || {});
        Object.entries(vars).forEach(([k, v]) => {
            if (k.startsWith('--')) document.documentElement.style.setProperty(k, String(v));
        });
    }
}"""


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
        candidate = BRANDS_DIR / name
    if not candidate.exists():
        raise FileNotFoundError(f"Brand token file not found: {brand_arg}")
    return json.loads(candidate.read_text(encoding="utf-8"))


def list_brands() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    if not BRANDS_DIR.exists():
        return items
    for path in sorted(BRANDS_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            css_vars = data.get("css_variables", {})
            items.append(
                {
                    "id": path.stem,
                    "name": data.get("name", path.stem),
                    "mode": data.get("mode", "dark"),
                    "variable_count": len(css_vars),
                    "accent_primary": css_vars.get("--accent-primary"),
                    "bg_canvas": css_vars.get("--bg-canvas"),
                    "path": str(path),
                }
            )
        except Exception:
            continue
    return items


def resolve_neutral_tint(
    base_hex: str,
    mode: str = "dark",
    neutral_temp: str = "auto",
    neutral_tint: Optional[str] = None,
) -> str:
    """Resolve effective neutral tint ('none'|'low'|'medium'), protecting dark mode against muddy green/yellow/orange casts."""
    temp = (neutral_temp or "auto").strip().lower()
    if temp not in VALID_NEUTRAL_TEMPS:
        raise ValueError(f"Invalid neutral_temp {neutral_temp!r}: expected one of {VALID_NEUTRAL_TEMPS}.")

    if neutral_tint is not None:
        tint = neutral_tint.strip().lower()
        if tint not in VALID_NEUTRAL_TINTS:
            raise ValueError(f"Invalid neutral_tint {neutral_tint!r}: expected one of {VALID_NEUTRAL_TINTS}.")
        return tint

    h0, s0, _ = color_math.hex_to_hsl(base_hex)
    is_dark = (mode or "dark").strip().lower() == "dark"

    if temp == "graphite":
        return "none"
    if temp == "stone":
        return "low"
    if s0 < LOW_SAT_PROTECTION_THRESHOLD and temp == "auto":
        return "none" if s0 < 8.0 else "low"
    # In dark mode, high-saturation orange/yellow/green hues (18..168 deg) default to 'low'
    # so dark charcoal surfaces do not get tinted into murky forest green or olive mud.
    if is_dark and temp == "auto" and (18.0 <= h0 <= 168.0) and s0 >= 45.0:
        return "low"
    return "medium"


def build_primary_ramp(base_hex: str) -> Dict[str, str]:
    """Build 9-shade primary ramp (100..900) with low-saturation (<20%) stone/monochrome protection."""
    h0, s0, l0 = color_math.hex_to_hsl(base_hex)
    low_sat = s0 < LOW_SAT_PROTECTION_THRESHOLD

    if low_sat:
        # Preserve restrained monochrome / architectural stone character without boosting into corporate blue.
        s_base = max(0.0, min(LOW_SAT_PROTECTION_THRESHOLD - 0.5, s0))
        l_base = max(28.0, min(58.0, l0))
    else:
        s_base = max(42.0, min(92.0, s0))
        l_base = max(36.0, min(58.0, l0))

    stops = [
        ("100", 94.0, +10.0, 0.35, "light"),
        ("200", 86.0, +8.0, 0.28, "light"),
        ("300", 74.0, +6.0, 0.20, "light"),
        ("400", 60.0, +3.0, 0.10, "light"),
        ("500", l_base, 0.0, 0.00, "none"),
        ("600", max(26.0, l_base - 9.0), +4.0, 0.12, "dark"),
        ("700", max(21.0, l_base - 17.0), +6.0, 0.22, "dark"),
        ("800", max(16.0, l_base - 24.0), +8.0, 0.30, "dark"),
        ("900", max(11.0, l_base - 31.0), +8.0, 0.36, "dark"),
    ]
    ramp: Dict[str, str] = {}
    for stop, l_t, s_delta, h_fac, direction in stops:
        if low_sat:
            h_t = h0
            s_t = max(0.0, min(LOW_SAT_PROTECTION_THRESHOLD - 0.5, s_base + s_delta * 0.12))
        else:
            if direction == "light":
                h_t = color_math.rotate_hue_toward(h0, (60.0, 180.0, 300.0), max_deg=20.0, factor=h_fac)
            elif direction == "dark":
                h_t = color_math.rotate_hue_toward(h0, (0.0, 120.0, 240.0), max_deg=20.0, factor=h_fac)
            else:
                h_t = h0
            s_t = max(28.0, min(96.0, s_base + s_delta))
        ramp[f"--primary-{stop}"] = color_math.hsl_to_hex(h_t, s_t, l_t)

    # Perceptual luminance guard for green/yellow hues: HSL L=30% in green has high relative luminance,
    # so ensure --primary-800 and --primary-900 stay genuinely dark enough for white text (>= 5.2:1).
    for dark_stop, min_white_ratio in (("--primary-800", 5.2), ("--primary-900", 7.5)):
        hx = ramp[dark_stop]
        if color_math.hex_contrast_ratio("#FFFFFF", hx) < min_white_ratio:
            hd, sd, ld = color_math.hex_to_hsl(hx)
            while ld > 4.0 and color_math.hex_contrast_ratio("#FFFFFF", hx) < min_white_ratio:
                ld = max(4.0, ld - 2.0)
                hx = color_math.hsl_to_hex(hd, sd, ld)
            ramp[dark_stop] = hx
    return ramp


def build_neutral_ramp(
    base_hex: str,
    mode: str = "dark",
    neutral_temp: str = "auto",
    neutral_tint: Optional[str] = None,
) -> Tuple[Dict[str, str], str, str]:
    """
    Build 11-shade neutral ramp (50..950) with decoupled substrate temperature and tint strength.
    Returns `(ramp, temp_label, effective_tint)`.
    """
    h0, s0, _ = color_math.hex_to_hsl(base_hex)
    temp = (neutral_temp or "auto").strip().lower()
    if temp not in VALID_NEUTRAL_TEMPS:
        raise ValueError(f"Invalid neutral_temp {neutral_temp!r}: expected one of {VALID_NEUTRAL_TEMPS}.")
    eff_tint = resolve_neutral_tint(base_hex, mode=mode, neutral_temp=temp, neutral_tint=neutral_tint)

    low_sat = s0 < LOW_SAT_PROTECTION_THRESHOLD

    if temp == "paper":
        neutral_hue = 40.0
        temp_label = "paper"
    elif temp == "warm":
        neutral_hue = 34.0
        temp_label = "warm"
    elif temp == "cool":
        neutral_hue = 216.0
        temp_label = "cool"
    elif temp == "stone":
        neutral_hue = 32.0
        temp_label = "stone"
    elif temp == "graphite":
        neutral_hue = 220.0
        temp_label = "graphite"
    else:
        neutral_hue = h0
        if low_sat:
            temp_label = "stone-neutral" if (mode or "dark").lower() == "light" else "graphite-neutral"
        else:
            is_warm = h0 < 75.0 or h0 >= 300.0
            temp_label = "warm-tinted" if is_warm else "cool-tinted"

    if eff_tint == "none":
        tint_s_light = 0.0
        tint_s_dark = 0.0
    elif eff_tint == "low":
        if temp == "paper":
            tint_s_light, tint_s_dark = 12.0, 6.0
        elif temp == "graphite":
            tint_s_light, tint_s_dark = 2.5, 2.5
        elif temp == "stone":
            tint_s_light, tint_s_dark = 6.5, 6.0
        elif low_sat and temp == "auto":
            cap = max(2.0, min(7.0, s0 * 0.45))
            tint_s_light, tint_s_dark = cap, cap
        else:
            tint_s_light, tint_s_dark = 6.0, 6.5
    else:  # medium
        if temp == "paper":
            tint_s_light, tint_s_dark = 24.0, 14.0
        elif temp == "warm":
            tint_s_light, tint_s_dark = 13.0, 16.0
        elif temp == "cool":
            tint_s_light, tint_s_dark = 15.0, 24.0
        elif temp == "stone":
            tint_s_light, tint_s_dark = 9.0, 9.0
        elif temp == "graphite":
            tint_s_light, tint_s_dark = 4.0, 4.0
        else:
            if low_sat:
                cap = max(3.0, min(9.0, s0 * 0.55))
                tint_s_light, tint_s_dark = cap, cap
            else:
                is_warm = neutral_hue < 75.0 or neutral_hue >= 300.0
                tint_s_light = 12.0 if is_warm else 16.0
                tint_s_dark = 18.0 if is_warm else 26.0

    levels = [
        ("50", 98.2 if temp == "paper" else 98.0, tint_s_light * (0.85 if temp == "paper" else 0.6)),
        ("100", 95.6 if temp == "paper" else 95.5, tint_s_light * (1.05 if temp == "paper" else 0.8)),
        ("200", 90.5 if temp == "paper" else 90.0, tint_s_light),
        ("300", 81.5, tint_s_light * 1.05),
        ("400", 65.0, tint_s_light * 1.05),
        ("500", 48.0, tint_s_dark * 0.75),
        ("600", 36.0, tint_s_dark * 0.85),
        ("700", 25.0, tint_s_dark * 0.95),
        ("800", 16.5, tint_s_dark * 1.05),
        ("900", 10.5, tint_s_dark * 1.1),
        ("950", 5.5, tint_s_dark * 1.15),
    ]
    ramp: Dict[str, str] = {}
    for stop, l_val, s_val in levels:
        ramp[f"--neutral-{stop}"] = color_math.hsl_to_hex(neutral_hue, min(32.0, max(0.0, s_val)), l_val)
    return ramp, temp_label, eff_tint


FONT_DISPLAY_GEOMETRIC_SANS = "'Space Grotesk', 'Inter', 'PingFang SC', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_DISPLAY_EDITORIAL_SERIF = "'Baskerville', 'Georgia', 'Songti SC', 'Noto Serif SC', serif"
FONT_DISPLAY_TECH_SANS = "'Inter', 'PingFang SC', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_DISPLAY_MONO = "'JetBrains Mono', 'SF Mono', 'Fira Code', 'Noto Sans SC', ui-monospace, monospace"

VALID_FONT_STYLES = ("auto", "sans", "serif", "mono")
VALID_BRAND_STYLES = ("default", "neo-brutalism")


def resolve_display_font_stack(
    neutral_temp: str,
    mode: str,
    font_style: str = "auto",
    style: str = "default",
) -> str:
    """Choose offline-friendly display font stack honoring explicit `--font-style` or substrate temperature."""
    fs = (font_style or "auto").strip().lower()
    if fs not in VALID_FONT_STYLES:
        raise ValueError(f"Invalid font_style {font_style!r}: expected one of {VALID_FONT_STYLES}.")
    st = (style or "default").strip().lower()
    if st not in VALID_BRAND_STYLES:
        raise ValueError(f"Invalid style {style!r}: expected one of {VALID_BRAND_STYLES}.")

    if fs == "sans":
        return FONT_DISPLAY_GEOMETRIC_SANS
    if fs == "serif":
        return FONT_DISPLAY_EDITORIAL_SERIF
    if fs == "mono":
        return FONT_DISPLAY_MONO

    if st == "neo-brutalism":
        return FONT_DISPLAY_GEOMETRIC_SANS

    temp = (neutral_temp or "auto").strip().lower()
    if temp in ("graphite", "cool"):
        return FONT_DISPLAY_GEOMETRIC_SANS
    if temp in ("paper", "warm", "stone"):
        return FONT_DISPLAY_EDITORIAL_SERIF
    return FONT_DISPLAY_TECH_SANS if (mode or "dark").strip().lower() == "dark" else FONT_DISPLAY_EDITORIAL_SERIF


def _compute_ecological_tertiary_hue(primary_h: float, secondary_h: Optional[float] = None) -> float:
    """Compute a color-wheel complementary / triadic ecological accent hue distinct from primary & secondary."""
    if secondary_h is None:
        return (primary_h + 150.0) % 360.0
    diff = ((secondary_h - primary_h + 540.0) % 360.0) - 180.0
    if abs(diff) < 40.0:
        return (primary_h + 180.0) % 360.0
    mid = (primary_h + diff / 2.0) % 360.0
    return (mid + 180.0) % 360.0


def parse_palette_extra(palette_extra: Optional[Any]) -> List[str]:
    """Parse optional `--palette-extra` CSV string or list into 1..4 validated #RRGGBB hexes."""
    if not palette_extra:
        return []
    if isinstance(palette_extra, str):
        raw_items = [s.strip() for s in palette_extra.split(",") if s.strip()]
    elif isinstance(palette_extra, (list, tuple)):
        raw_items = [str(s).strip() for s in palette_extra if str(s).strip()]
    else:
        raise ValueError(f"Invalid palette_extra value: {palette_extra!r}")
    if len(raw_items) > 4:
        raise ValueError(f"palette_extra supports at most 4 extra colors (--accent-3..--accent-6), got {len(raw_items)}.")
    return [color_math.rgb_to_hex(color_math.parse_hex(hx)) for hx in raw_items]


def synthesize_brand_tokens(
    name: str,
    base_hex: str,
    mode: str = "dark",
    display_name: Optional[str] = None,
    neutral_temp: str = "auto",
    neutral_tint: Optional[str] = None,
    accent_hex: Optional[str] = None,
    font_style: str = "auto",
    bg_hex: Optional[str] = None,
    ink_hex: Optional[str] = None,
    monochrome: bool = False,
    style: str = "default",
    palette_extra: Optional[Any] = None,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Synthesize a WCAG AA-verified 118+ variable Brand Design Token JSON with:
      - Decoupled neutral substrate temperature (`--neutral-temp`) & tint control (`--neutral-tint`)
      - Explicit display font locking (`--font-style`: auto|sans|serif|mono)
      - Exact canvas & ink pinning (`--bg-hex`, `--ink-hex`) with automatic WCAG verification
      - Monochrome luxury metallic scaling (`--monochrome`) suppressing clashing complementary accents
      - Aesthetic style modes (`--style`: default|neo-brutalism) with pure-black heavy borders & zero-blur offset shadows
      - Business/fintech semantic status tokens (`--status-success|warning|danger|info` + `-surface/-border/-text`)
        automatically WCAG-verified (>= 4.5:1) against active canvas/surface in both light & dark modes
      - Optional extra multi-category / storybook accent scales (`--palette-extra "#HEX1,#HEX2"` -> `--accent-3-*`, `--accent-4-*`...)
      - Dual-accent clash secondary color (`--accent-hex`) paired with `--accent-secondary-soft`,
        `--accent-secondary-text`, `--accent-secondary-fill`, and `--text-on-accent-secondary-fill`
      - Low-saturation (<20%) stone/monochrome protection
    """
    safe_id = re.sub(r"[^a-z0-9_]+", "_", name.strip().lower()).strip("_") or "custom_brand"
    h0, s0, _ = color_math.hex_to_hsl(base_hex)
    low_sat = s0 < LOW_SAT_PROTECTION_THRESHOLD
    norm_mode = (mode or "dark").strip().lower()
    is_dark = norm_mode == "dark"
    norm_temp = (neutral_temp or "auto").strip().lower()
    norm_font_style = (font_style or "auto").strip().lower()
    norm_style = (style or "default").strip().lower()
    is_brutal = norm_style == "neo-brutalism"

    if norm_font_style not in VALID_FONT_STYLES:
        raise ValueError(f"Invalid font_style {font_style!r}: expected one of {VALID_FONT_STYLES}.")
    if norm_style not in VALID_BRAND_STYLES:
        raise ValueError(f"Invalid style {style!r}: expected one of {VALID_BRAND_STYLES}.")
    if accent_hex:
        color_math.parse_hex(accent_hex)  # Validate early
    if bg_hex:
        color_math.parse_hex(bg_hex)
    if ink_hex:
        color_math.parse_hex(ink_hex)
    extra_hexes = parse_palette_extra(palette_extra)

    primary = build_primary_ramp(base_hex)
    neutral, temp_label, eff_tint = build_neutral_ramp(
        base_hex,
        mode=norm_mode,
        neutral_temp=norm_temp,
        neutral_tint=neutral_tint,
    )
    font_display = resolve_display_font_stack(norm_temp, norm_mode, font_style=norm_font_style, style=norm_style)

    if is_dark:
        if bg_hex:
            bg_canvas = color_math.rgb_to_hex(color_math.parse_hex(bg_hex))
            bg_surface, bg_elevated = color_math.derive_surface_pair(bg_canvas, is_dark=True)
        else:
            bg_canvas = neutral["--neutral-950"]
            bg_surface = neutral["--neutral-900"]
            bg_elevated = neutral["--neutral-800"]
        bg_glass = color_math.rgba_str(bg_surface, 0.76)
        bg_glass_strong = color_math.rgba_str(bg_canvas, 0.90)
        border_subtle = color_math.rgba_str(neutral["--neutral-400"], 0.14)

        if ink_hex:
            text_primary, text_secondary, text_muted = color_math.derive_ink_hierarchy(
                ink_hex, bg_canvas, bg_surface, is_dark=True
            )
        else:
            text_primary, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-50"], (bg_canvas, bg_surface), 7.0, prefer_lighter=True
            )
            text_secondary, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-300"], (bg_canvas, bg_surface), 5.5, prefer_lighter=True
            )
            text_muted, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-400"], (bg_canvas, bg_surface), 4.6, prefer_lighter=True
            )

        accent_primary, _ = color_math.ensure_wcag_contrast_multi(
            primary["--primary-400"], (bg_canvas, bg_surface, bg_elevated), min_ratio=4.7, prefer_lighter=True
        )
        if accent_hex:
            ah, asat, al = color_math.hex_to_hsl(accent_hex)
            accent_seed = color_math.hsl_to_hex(ah, asat, max(54.0, min(72.0, al)))
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                accent_seed, (bg_canvas, bg_surface, bg_elevated), min_ratio=5.0, prefer_lighter=True
            )
            if monochrome:
                tert_seed = color_math.hsl_to_hex(h0, max(8.0, min(38.0, s0 * 0.55)), 62.0)
            else:
                tert_h = _compute_ecological_tertiary_hue(h0, ah)
                tert_seed = color_math.hsl_to_hex(tert_h, max(44.0, min(66.0, (s0 + asat) * 0.45)), 62.0)
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                tert_seed, (bg_canvas, bg_surface, bg_elevated), min_ratio=4.6, prefer_lighter=True
            )
        elif monochrome:
            # Same-hue restrained metallic scale (e.g. obsidian + champagne gold / brushed platinum)
            metal_sat_sec = max(10.0, min(48.0, s0 * 0.72))
            metal_sat_tert = max(6.0, min(34.0, s0 * 0.50))
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(h0, metal_sat_sec, 78.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.8,
                prefer_lighter=True,
            )
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(h0, metal_sat_tert, 62.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.6,
                prefer_lighter=True,
            )
        elif low_sat:
            stone_sat = min(14.0, max(s0, 4.0))
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(h0, stone_sat, 72.0), (bg_canvas, bg_surface, bg_elevated), min_ratio=4.6, prefer_lighter=True
            )
            tert_h = _compute_ecological_tertiary_hue(h0, None)
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(tert_h, min(18.0, max(s0, 6.0)), 66.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.6,
                prefer_lighter=True,
            )
        else:
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex((h0 + 38.0) % 360.0, 74.0, 68.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.6,
                prefer_lighter=True,
            )
            tert_h = _compute_ecological_tertiary_hue(h0, (h0 + 38.0) % 360.0)
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(tert_h, 58.0, 64.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.6,
                prefer_lighter=True,
            )

        text_on_accent, _ = color_math.ensure_wcag_contrast(neutral["--neutral-950"], accent_primary, 4.8, prefer_lighter=False)
        if color_math.hex_contrast_ratio(text_on_accent, accent_primary) < 4.5:
            text_on_accent, _ = color_math.ensure_wcag_contrast("#FFFFFF", accent_primary, 4.8, prefer_lighter=True)

        shadow_rgb = bg_canvas
        bevel_top = "inset 0 1px 0 rgba(255, 255, 255, 0.08)"
        bevel_inset = f"inset 0 2px 4px {color_math.rgba_str(shadow_rgb, 0.48)}"
        bleed_ring = f"inset 0 0 0 1px {color_math.rgba_str(neutral['--neutral-50'], 0.11)}"
        elev = {
            "--elevation-1": f"0 1px 3px {color_math.rgba_str(shadow_rgb, 0.45)}, 0 1px 2px {color_math.rgba_str(shadow_rgb, 0.30)}",
            "--elevation-2": f"0 4px 10px {color_math.rgba_str(shadow_rgb, 0.44)}, 0 2px 4px {color_math.rgba_str(shadow_rgb, 0.32)}, inset 0 1px 0 rgba(255, 255, 255, 0.06)",
            "--elevation-3": f"0 10px 24px {color_math.rgba_str(shadow_rgb, 0.50)}, 0 4px 8px {color_math.rgba_str(shadow_rgb, 0.34)}, inset 0 1px 0 rgba(255, 255, 255, 0.07)",
            "--elevation-4": f"0 18px 40px {color_math.rgba_str(shadow_rgb, 0.58)}, 0 6px 14px {color_math.rgba_str(shadow_rgb, 0.38)}, inset 0 1px 0 rgba(255, 255, 255, 0.08)",
            "--elevation-5": f"0 28px 68px {color_math.rgba_str(shadow_rgb, 0.72)}, 0 10px 22px {color_math.rgba_str(shadow_rgb, 0.44)}, inset 0 1px 0 rgba(255, 255, 255, 0.10)",
        }
        scrim_base = bg_canvas
        radii = ("6px", "12px", "20px", "28px")
    else:
        if bg_hex:
            bg_canvas = color_math.rgb_to_hex(color_math.parse_hex(bg_hex))
            bg_surface, bg_elevated = color_math.derive_surface_pair(bg_canvas, is_dark=False)
        else:
            bg_canvas = neutral["--neutral-100"]
            bg_surface = "#FFFFFF" if temp_label not in ("paper", "stone") else neutral["--neutral-50"]
            bg_elevated = neutral["--neutral-200"]
        bg_glass = color_math.rgba_str(bg_canvas, 0.86)
        bg_glass_strong = "rgba(255, 255, 255, 0.94)"
        border_subtle = color_math.rgba_str(neutral["--neutral-900"], 0.11)

        if ink_hex:
            text_primary, text_secondary, text_muted = color_math.derive_ink_hierarchy(
                ink_hex, bg_canvas, bg_surface, is_dark=False
            )
        else:
            text_primary, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-900"], (bg_canvas, bg_surface), 8.0, prefer_lighter=False
            )
            text_secondary, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-700"], (bg_canvas, bg_surface), 5.5, prefer_lighter=False
            )
            text_muted, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-600"], (bg_canvas, bg_surface), 4.7, prefer_lighter=False
            )

        accent_primary, _ = color_math.ensure_wcag_contrast_multi(
            primary["--primary-600"], (bg_canvas, bg_surface, bg_elevated), min_ratio=4.8, prefer_lighter=False
        )
        if accent_hex:
            ah, asat, al = color_math.hex_to_hsl(accent_hex)
            accent_seed = color_math.hsl_to_hex(ah, asat, max(30.0, min(50.0, al)))
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                accent_seed, (bg_canvas, bg_surface, bg_elevated), min_ratio=5.0, prefer_lighter=False
            )
            if monochrome:
                tert_seed = color_math.hsl_to_hex(h0, max(6.0, min(34.0, s0 * 0.50)), 36.0)
            else:
                tert_h = _compute_ecological_tertiary_hue(h0, ah)
                tert_seed = color_math.hsl_to_hex(tert_h, max(42.0, min(60.0, (s0 + asat) * 0.45)), 34.0)
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                tert_seed, (bg_canvas, bg_surface, bg_elevated), min_ratio=4.6, prefer_lighter=False
            )
        elif monochrome:
            metal_sat_sec = max(10.0, min(46.0, s0 * 0.72))
            metal_sat_tert = max(6.0, min(32.0, s0 * 0.50))
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(h0, metal_sat_sec, 28.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=5.0,
                prefer_lighter=False,
            )
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(h0, metal_sat_tert, 36.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.6,
                prefer_lighter=False,
            )
        elif low_sat:
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-800"], (bg_canvas, bg_surface, bg_elevated), min_ratio=5.0, prefer_lighter=False
            )
            tert_h = _compute_ecological_tertiary_hue(h0, None)
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(tert_h, min(18.0, max(s0, 5.0)), 34.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.6,
                prefer_lighter=False,
            )
        else:
            accent_secondary, _ = color_math.ensure_wcag_contrast_multi(
                neutral["--neutral-800"], (bg_canvas, bg_surface, bg_elevated), min_ratio=5.0, prefer_lighter=False
            )
            tert_h = _compute_ecological_tertiary_hue(h0, None)
            accent_tertiary, _ = color_math.ensure_wcag_contrast_multi(
                color_math.hsl_to_hex(tert_h, 48.0, 34.0),
                (bg_canvas, bg_surface, bg_elevated),
                min_ratio=4.6,
                prefer_lighter=False,
            )

        text_on_accent, _ = color_math.ensure_wcag_contrast("#FFFFFF", accent_primary, 4.8, prefer_lighter=True)

        shadow_rgb = neutral["--neutral-900"]
        bevel_top = "inset 0 1px 0 rgba(255, 255, 255, 0.90)"
        bevel_inset = f"inset 0 2px 4px {color_math.rgba_str(shadow_rgb, 0.08)}"
        bleed_ring = f"inset 0 0 0 1px {color_math.rgba_str(shadow_rgb, 0.12)}"
        elev = {
            "--elevation-1": f"0 1px 3px {color_math.rgba_str(shadow_rgb, 0.08)}, 0 1px 2px {color_math.rgba_str(shadow_rgb, 0.05)}",
            "--elevation-2": f"0 4px 10px {color_math.rgba_str(shadow_rgb, 0.07)}, 0 2px 4px {color_math.rgba_str(shadow_rgb, 0.05)}",
            "--elevation-3": f"0 10px 22px {color_math.rgba_str(shadow_rgb, 0.09)}, 0 3px 6px {color_math.rgba_str(shadow_rgb, 0.05)}",
            "--elevation-4": f"0 18px 36px {color_math.rgba_str(shadow_rgb, 0.11)}, 0 6px 12px {color_math.rgba_str(shadow_rgb, 0.06)}",
            "--elevation-5": f"0 26px 56px {color_math.rgba_str(shadow_rgb, 0.15)}, 0 8px 18px {color_math.rgba_str(shadow_rgb, 0.08)}",
        }
        scrim_base = bg_canvas
        radii = ("4px", "8px", "14px", "20px")

    # Border & shadow style overrides for `--style neo-brutalism` (AP-16 exempt)
    border_strong = color_math.rgba_str(accent_primary, 0.40)
    border_card = f"1px solid {border_subtle}"
    border_heavy = f"2px solid {border_strong}"
    shadow_glow = f"0 0 40px {color_math.rgba_str(accent_primary, 0.24)}"
    if is_brutal:
        border_subtle = "#000000"
        border_strong = "#000000"
        border_card = "2px solid #000000"
        border_heavy = "3px solid #000000"
        bevel_top = "none"
        bevel_inset = "none"
        bleed_ring = "inset 0 0 0 2px #000000"
        elev = {
            "--elevation-1": "3px 3px 0 #000000",
            "--elevation-2": "3px 3px 0 #000000",
            "--elevation-3": "5px 5px 0 #000000",
            "--elevation-4": "8px 8px 0 #000000",
            "--elevation-5": "8px 8px 0 #000000",
        }
        shadow_glow = "none"
        radii = ("0px", "2px", "4px", "6px")

    # Paired soft capsule background + WCAG-verified text color for secondary accent pills
    sec_soft_alpha = 0.14 if is_dark else 0.10
    accent_secondary_soft = color_math.rgba_str(accent_secondary, sec_soft_alpha)
    sec_soft_bgs = (
        color_math.composite_rgba_over_hex(accent_secondary, sec_soft_alpha, bg_canvas),
        color_math.composite_rgba_over_hex(accent_secondary, sec_soft_alpha, bg_surface),
        color_math.composite_rgba_over_hex(accent_secondary, sec_soft_alpha, bg_elevated),
    )
    accent_secondary_text, _ = color_math.ensure_wcag_contrast_multi(
        accent_secondary, sec_soft_bgs, min_ratio=4.8, prefer_lighter=is_dark
    )

    # Vivid geometric block fill: preserve original --accent-hex vibrancy (e.g. Pop Yellow #EAB308 in light mode)
    # alongside an automatically matched high-contrast foreground ink (e.g. #100F0C vs #FFFFFF).
    accent_secondary_fill = (
        color_math.rgb_to_hex(color_math.parse_hex(accent_hex)) if accent_hex else accent_secondary
    )
    text_on_accent_secondary_fill, _ = color_math.pick_high_contrast_ink(
        accent_secondary_fill, dark_ink="#100F0C", light_ink="#FFFFFF", min_ratio=4.5
    )

    text_on_colored_primary, _ = color_math.ensure_wcag_contrast(primary["--primary-100"], primary["--primary-800"], 7.0, prefer_lighter=True)
    text_on_colored_secondary, _ = color_math.ensure_wcag_contrast(primary["--primary-200"], primary["--primary-800"], 4.8, prefer_lighter=True)

    # Business / Fintech Semantic Status Tokens (success / warning / danger / info)
    # Automatically WCAG-verified (>= 4.5:1) against current bg_canvas (including pinned --bg-hex) & composited surfaces.
    status_seeds = {
        "success": (152.0, 64.0, 58.0 if is_dark else 32.0),
        "warning": (36.0, 82.0, 64.0 if is_dark else 34.0),
        "danger": (2.0, 76.0, 64.0 if is_dark else 40.0),
        "info": (210.0, 76.0, 64.0 if is_dark else 38.0),
    }
    status_vars: Dict[str, str] = {}
    status_wcag_pairs: List[Tuple[str, str, str, float]] = []
    st_surf_alpha = 0.14 if is_dark else 0.10
    st_border_alpha = 0.42 if is_dark else 0.34
    for st_name, (sh, ss, sl) in status_seeds.items():
        st_seed = color_math.hsl_to_hex(sh, ss, sl)
        st_color, _ = color_math.ensure_wcag_contrast_multi(
            st_seed, (bg_canvas, bg_surface, bg_elevated), min_ratio=4.6, prefer_lighter=is_dark
        )
        st_surface = color_math.rgba_str(st_color, st_surf_alpha)
        st_border = st_color if is_brutal else color_math.rgba_str(st_color, st_border_alpha)
        st_comp_bgs = (
            color_math.composite_rgba_over_hex(st_color, st_surf_alpha, bg_canvas),
            color_math.composite_rgba_over_hex(st_color, st_surf_alpha, bg_surface),
            color_math.composite_rgba_over_hex(st_color, st_surf_alpha, bg_elevated),
        )
        st_text, _ = color_math.ensure_wcag_contrast_multi(
            st_color, st_comp_bgs, min_ratio=4.7, prefer_lighter=is_dark
        )
        status_vars[f"--status-{st_name}"] = st_color
        status_vars[f"--status-{st_name}-surface"] = st_surface
        status_vars[f"--status-{st_name}-border"] = st_border
        status_vars[f"--status-{st_name}-text"] = st_text
        status_wcag_pairs.append((f"status-{st_name} / bg-canvas", st_color, bg_canvas, 4.5))
        status_wcag_pairs.append((f"status-{st_name}-text / status-{st_name}-surface", st_text, st_comp_bgs[2], 4.5))

    # Optional Extra Multi-Category / Storybook Accent Scales (`--palette-extra` -> --accent-3-*, --accent-4-*, ...)
    extra_vars: Dict[str, str] = {}
    extra_wcag_pairs: List[Tuple[str, str, str, float]] = []
    for offset, raw_ex_hex in enumerate(extra_hexes):
        slot_num = 3 + offset
        eh, es, el = color_math.hex_to_hsl(raw_ex_hex)
        ex_seed = color_math.hsl_to_hex(eh, es, max(54.0, min(72.0, el)) if is_dark else max(30.0, min(48.0, el)))
        ex_color, _ = color_math.ensure_wcag_contrast_multi(
            ex_seed, (bg_canvas, bg_surface, bg_elevated), min_ratio=4.6, prefer_lighter=is_dark
        )
        ex_surf_alpha = 0.14 if is_dark else 0.10
        ex_surface = color_math.rgba_str(ex_color, ex_surf_alpha)
        ex_border = "#000000" if is_brutal else color_math.rgba_str(ex_color, 0.38 if is_dark else 0.30)
        ex_comp_bgs = (
            color_math.composite_rgba_over_hex(ex_color, ex_surf_alpha, bg_canvas),
            color_math.composite_rgba_over_hex(ex_color, ex_surf_alpha, bg_surface),
            color_math.composite_rgba_over_hex(ex_color, ex_surf_alpha, bg_elevated),
        )
        ex_text, _ = color_math.ensure_wcag_contrast_multi(
            ex_color, ex_comp_bgs, min_ratio=4.7, prefer_lighter=is_dark
        )
        ex_on_fill, _ = color_math.pick_high_contrast_ink(
            raw_ex_hex, dark_ink="#100F0C", light_ink="#FFFFFF", min_ratio=4.5
        )
        extra_vars[f"--accent-{slot_num}"] = ex_color
        extra_vars[f"--accent-{slot_num}-surface"] = ex_surface
        extra_vars[f"--accent-{slot_num}-border"] = ex_border
        extra_vars[f"--accent-{slot_num}-text"] = ex_text
        extra_vars[f"--accent-{slot_num}-fill"] = raw_ex_hex
        extra_vars[f"--text-on-accent-{slot_num}-fill"] = ex_on_fill
        extra_wcag_pairs.append((f"accent-{slot_num} / bg-canvas", ex_color, bg_canvas, 4.5))
        extra_wcag_pairs.append((f"accent-{slot_num}-text / accent-{slot_num}-surface", ex_text, ex_comp_bgs[2], 4.5))
        extra_wcag_pairs.append((f"text-on-accent-{slot_num}-fill / accent-{slot_num}-fill", ex_on_fill, raw_ex_hex, 4.5))

    css_variables: Dict[str, str] = {
        **neutral,
        **primary,
        "--bg-canvas": bg_canvas,
        "--bg-surface": bg_surface,
        "--bg-elevated": bg_elevated,
        "--bg-glass": bg_glass,
        "--bg-glass-strong": bg_glass_strong,
        "--border-subtle": border_subtle,
        "--border-strong": border_strong,
        "--border-card": border_card,
        "--border-heavy": border_heavy,
        "--text-primary": text_primary,
        "--text-secondary": text_secondary,
        "--text-muted": text_muted,
        "--text-on-accent": text_on_accent,
        "--text-on-colored-primary": text_on_colored_primary,
        "--text-on-colored-secondary": text_on_colored_secondary,
        "--accent-primary": accent_primary,
        "--accent-secondary": accent_secondary,
        "--accent-secondary-soft": accent_secondary_soft,
        "--accent-secondary-text": accent_secondary_text,
        "--accent-secondary-fill": accent_secondary_fill,
        "--text-on-accent-secondary-fill": text_on_accent_secondary_fill,
        "--accent-tertiary": accent_tertiary,
        "--accent-soft": color_math.rgba_str(accent_primary, 0.13 if is_dark else 0.09),
        "--accent-glow": color_math.rgba_str(accent_primary, 0.28 if is_dark else 0.16),
        **status_vars,
        **extra_vars,
        "--font-display": font_display,
        "--font-sans": "'Inter', 'PingFang SC', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif",
        "--font-mono": "'JetBrains Mono', 'SF Mono', 'Fira Code', ui-monospace, monospace",
        "--text-xs": "12px",
        "--text-sm": "14px",
        "--text-base": "16px",
        "--text-md": "18px",
        "--text-lg": "20px",
        "--text-xl": "24px",
        "--text-2xl": "30px",
        "--text-3xl": "36px",
        "--text-4xl": "48px",
        "--text-5xl": "60px",
        "--text-hero": "clamp(42px, 4.6vw, 70px)",
        "--leading-display": "1.08",
        "--leading-title": "1.22",
        "--leading-body": "1.6",
        "--tracking-display": "-0.025em",
        "--tracking-caps": "0.10em",
        "--space-1": "4px",
        "--space-2": "8px",
        "--space-3": "12px",
        "--space-4": "16px",
        "--space-6": "24px",
        "--space-8": "32px",
        "--space-12": "48px",
        "--space-16": "64px",
        "--space-24": "96px",
        "--radius-sm": radii[0],
        "--radius-md": radii[1],
        "--radius-lg": radii[2],
        "--radius-xl": radii[3],
        "--radius-pill": "9999px",
        "--bevel-raised-top": bevel_top,
        "--bevel-inset-top": bevel_inset,
        "--img-bleed-ring": bleed_ring,
        **elev,
        "--shadow-card": elev["--elevation-3"],
        "--shadow-elevated": elev["--elevation-5"],
        "--shadow-glow": shadow_glow,
        "--scrim-left": f"linear-gradient(90deg, {color_math.rgba_str(scrim_base, 0.95)} 0%, {color_math.rgba_str(scrim_base, 0.78)} 45%, {color_math.rgba_str(scrim_base, 0.14)} 100%)",
        "--scrim-right": f"linear-gradient(270deg, {color_math.rgba_str(scrim_base, 0.95)} 0%, {color_math.rgba_str(scrim_base, 0.78)} 45%, {color_math.rgba_str(scrim_base, 0.14)} 100%)",
        "--scrim-top": f"linear-gradient(180deg, {color_math.rgba_str(scrim_base, 0.94)} 0%, {color_math.rgba_str(scrim_base, 0.68)} 45%, {color_math.rgba_str(scrim_base, 0.12)} 100%)",
        "--scrim-bottom": f"linear-gradient(0deg, {color_math.rgba_str(scrim_base, 0.95)} 0%, {color_math.rgba_str(scrim_base, 0.74)} 45%, {color_math.rgba_str(scrim_base, 0.10)} 100%)",
        "--scrim-radial": f"radial-gradient(circle at 50% 50%, {color_math.rgba_str(scrim_base, 0.85)} 0%, {color_math.rgba_str(scrim_base, 0.48)} 65%, {color_math.rgba_str(scrim_base, 0.20)} 100%)",
        "--grid-line": color_math.rgba_str(neutral["--neutral-400"] if is_dark else neutral["--neutral-900"], 0.11),
        "--safe-margin": "7%",
        "--ease-enter": "cubic-bezier(0.16, 1, 0.3, 1)",
        "--ease-exit": "cubic-bezier(0.7, 0, 0.84, 0)",
        "--ease-spring": "cubic-bezier(0.22, 1.28, 0.36, 1)",
        "--dur-fast": "240ms",
        "--dur-base": "480ms",
        "--dur-slow": "820ms",
        "--stagger-step": "80ms",
    }

    brand_json: Dict[str, Any] = {
        "meta": {
            "id": safe_id,
            "name": display_name or f"{safe_id.replace('_', ' ').title()} ({norm_mode.title()})",
            "description": (
                f"Auto-synthesized {norm_mode}-mode {len(css_variables)}-variable brand design system "
                f"anchored at {base_hex.upper()} (neutral={temp_label}, tint={eff_tint}) with WCAG-verified pairings."
            ),
            "mode": norm_mode,
            "neutral_temperature": temp_label,
            "neutral_tint": eff_tint,
            "font_style": norm_font_style,
            "style": norm_style,
            "monochrome": bool(monochrome),
            "pinned_bg_hex": bg_canvas if bg_hex else None,
            "pinned_ink_hex": text_primary if ink_hex else None,
            "low_saturation_protected": low_sat,
            "recommended_asset_brightness": "dark" if is_dark else "light",
            "primary_hue_hex": bg_canvas,
            "accent_hue_hex": accent_primary,
            "accent_secondary_hex": accent_secondary,
            "accent_secondary_fill_hex": accent_secondary_fill,
            "dual_accent_input_hex": accent_hex.upper() if accent_hex else None,
            "palette_extra_hexes": extra_hexes,
        },
        "typography": {
            "scale_strategy": "hand-crafted-integer-px",
            "base_size_px": 16,
            "weights": {"regular": 400, "medium": 500, "semibold": 600, "bold": 700, "extrabold": 800},
            "font_display": css_variables["--font-display"],
            "font_sans": css_variables["--font-sans"],
            "font_mono": css_variables["--font-mono"],
        },
        "css_variables": css_variables,
    }

    wcag_pairs = [
        ("text-primary / bg-canvas", text_primary, bg_canvas, 4.5),
        ("text-primary / bg-surface", text_primary, bg_surface, 4.5),
        ("text-secondary / bg-surface", text_secondary, bg_surface, 4.5),
        ("text-muted / bg-surface", text_muted, bg_surface, 4.5),
        ("accent-primary / bg-surface", accent_primary, bg_surface, 4.5),
        ("text-on-accent / accent-primary", text_on_accent, accent_primary, 4.5),
        ("text-on-colored-secondary / primary-800", text_on_colored_secondary, primary["--primary-800"], 4.5),
        ("accent-secondary / bg-canvas", accent_secondary, bg_canvas, 5.0 if accent_hex else 4.5),
        ("accent-secondary / bg-elevated", accent_secondary, bg_elevated, 5.0 if accent_hex else 4.5),
        ("accent-secondary-text / accent-secondary-soft", accent_secondary_text, sec_soft_bgs[2], 4.5),
        ("text-on-accent-secondary-fill / accent-secondary-fill", text_on_accent_secondary_fill, accent_secondary_fill, 4.5),
        ("accent-tertiary / bg-surface", accent_tertiary, bg_surface, 4.5),
        *status_wcag_pairs,
        *extra_wcag_pairs,
    ]
    wcag_report: List[Dict[str, Any]] = []
    for label, fg, bg, req in wcag_pairs:
        r = color_math.hex_contrast_ratio(fg, bg)
        wcag_report.append({"pair": label, "fg": fg, "bg": bg, "ratio": r, "required": req, "pass": r >= req})

    return brand_json, wcag_report
