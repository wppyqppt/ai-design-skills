#!/usr/bin/env python3
"""
Asset-Driven Designer — Stage 3: Automated Rendering, DOM Geometric Audit & Multi-Format Export.

Powered by Python Playwright (Chromium).
Capabilities:
  1. Renders HTML/SVG at configurable viewport WxH and device_scale_factor (default 2x).
  2. Waits for networkidle + document.fonts.ready, optionally injects brands/*.json tokens.
  3. Runs automated DOM visual audit:
     - Broken <img> detection (complete && naturalWidth > 0) + aspect-ratio distortion check
     - CSS background-image URL HTTP status & local-path check
     - Text overflow (scrollWidth > clientWidth / scrollHeight > clientHeight), overlap,
       and short-edge 6% safe-margin boundary violation check
     - WCAG contrast estimation between computed text color & composited background/scrim
  4. Exports @2x PNG, vector-preserving PDF, and/or multi-size extension sets (16:9 / 9:16 / 3:4).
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

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

SKILL_ROOT = Path(__file__).resolve().parent.parent

MULTI_SIZE_PRESETS: Dict[str, Tuple[int, int]] = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "3:4": (1200, 1600),
    "4:3": (1600, 1200),
    "1:1": (1440, 1440),
}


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
        # Try brands/<name>.json under skill root
        name = brand_arg if brand_arg.endswith(".json") else f"{brand_arg}.json"
        candidate = SKILL_ROOT / "brands" / name
    if not candidate.exists():
        raise FileNotFoundError(f"Brand token file not found: {brand_arg}")
    return json.loads(candidate.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# In-Page Automated Visual Audit JavaScript
# ---------------------------------------------------------------------------
AUDIT_JS = r"""
({ safeMarginPct, viewportW, viewportH, networkStatusMap }) => {
  const safeMarginPx = Math.min(viewportW, viewportH) * (safeMarginPct / 100.0);
  const errors = [];
  const warnings = [];

  let _adsUidCounter = 0;
  const ensureUid = (el) => {
    if (!el || el.nodeType !== 1) return null;
    let uid = el.getAttribute('data-ads-uid');
    if (!uid) {
      uid = `ads-${_adsUidCounter++}`;
      el.setAttribute('data-ads-uid', uid);
    }
    return uid;
  };

  const getSelector = (el) => {
    if (!el || el.nodeType !== 1) return 'unknown';
    const slot = el.getAttribute('data-slot');
    if (slot) return `${el.tagName.toLowerCase()}[data-slot="${slot}"]`;
    if (el.id) return `${el.tagName.toLowerCase()}#${el.id}`;
    const cls = typeof el.className === 'string'
      ? el.className.trim().split(/\s+/).slice(0, 2).join('.')
      : '';
    return cls ? `${el.tagName.toLowerCase()}.${cls}` : el.tagName.toLowerCase();
  };

  const isVisible = (el) => {
    if (!el || el.nodeType !== 1) return false;
    const style = window.getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity) === 0) {
      return false;
    }
    const rect = el.getBoundingClientRect();
    return rect.width > 0.5 && rect.height > 0.5;
  };

  // --- Color parsing & WCAG contrast math ---
  const parseRgba = (str) => {
    if (!str || str === 'transparent') return [0, 0, 0, 0];
    const m = str.match(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)/);
    if (!m) return null;
    return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), m[4] !== undefined ? parseFloat(m[4]) : 1.0];
  };

  const compositeOver = (fg, bg) => {
    const a = fg[3];
    const outA = a + bg[3] * (1 - a);
    if (outA <= 0) return [0, 0, 0, 0];
    return [
      (fg[0] * a + bg[0] * bg[3] * (1 - a)) / outA,
      (fg[1] * a + bg[1] * bg[3] * (1 - a)) / outA,
      (fg[2] * a + bg[2] * bg[3] * (1 - a)) / outA,
      outA,
    ];
  };

  const relLuminance = ([r, g, b]) => {
    const lin = [r, g, b].map((c) => {
      const v = c / 255.0;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
  };

  const contrastRatio = (rgb1, rgb2) => {
    const l1 = relLuminance(rgb1);
    const l2 = relLuminance(rgb2);
    const bright = Math.max(l1, l2);
    const dark = Math.min(l1, l2);
    return (bright + 0.05) / (dark + 0.05);
  };

  const rgbToHsl = ([r, g, b]) => {
    const rn = r / 255, gn = g / 255, bn = b / 255;
    const max = Math.max(rn, gn, bn), min = Math.min(rn, gn, bn);
    const l = (max + min) / 2;
    const d = max - min;
    if (d === 0) return [0, 0, l];
    const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
    let h = 0;
    if (max === rn) h = ((gn - bn) / d + (gn < bn ? 6 : 0)) / 6;
    else if (max === gn) h = ((bn - rn) / d + 2) / 6;
    else h = ((rn - gn) / d + 4) / 6;
    return [h * 360, s, l];
  };

  const extractGradientRgbaAt = (bgImage, elRect, scRect) => {
    if (!bgImage || bgImage === 'none') return null;
    const stopMatches = [...bgImage.matchAll(/rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)(?:\s+([\d.]+)%)?/g)];
    if (!stopMatches.length) return null;
    const stops = stopMatches.map((m, idx) => ({
      rgba: [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), m[4] !== undefined ? parseFloat(m[4]) : 1.0],
      pct: m[5] !== undefined ? parseFloat(m[5]) : (stopMatches.length > 1 ? (idx / (stopMatches.length - 1)) * 100 : 0),
    }));
    if (stops.length === 1 || !elRect || !scRect || scRect.width <= 0 || scRect.height <= 0) {
      return stops.reduce((best, cur) => (!best || cur.rgba[3] > best.rgba[3] ? cur : best), null).rgba;
    }

    // Estimate element center position along directional linear-gradient axis
    let frac = 0.0;
    const degMatch = bgImage.match(/linear-gradient\(\s*([\d.]+)deg/i);
    const cx = (elRect.left + elRect.right) / 2;
    const cy = (elRect.top + elRect.bottom) / 2;
    if (degMatch) {
      const deg = ((parseFloat(degMatch[1]) % 360) + 360) % 360;
      if (deg >= 45 && deg < 135) frac = (cx - scRect.left) / scRect.width;         // 90deg left->right
      else if (deg >= 225 && deg < 315) frac = 1 - (cx - scRect.left) / scRect.width; // 270deg right->left
      else if (deg >= 135 && deg < 225) frac = (cy - scRect.top) / scRect.height;     // 180deg top->bottom
      else frac = 1 - (cy - scRect.top) / scRect.height;                              // 0deg bottom->top
    } else if (/radial-gradient/i.test(bgImage)) {
      const dx = (cx - (scRect.left + scRect.width / 2)) / (scRect.width / 2);
      const dy = (cy - (scRect.top + scRect.height / 2)) / (scRect.height / 2);
      frac = Math.sqrt(dx * dx + dy * dy);
    } else {
      return stops.reduce((best, cur) => (!best || cur.rgba[3] > best.rgba[3] ? cur : best), null).rgba;
    }

    const posPct = Math.max(0, Math.min(100, frac * 100));
    stops.sort((a, b) => a.pct - b.pct);
    if (posPct <= stops[0].pct) return stops[0].rgba;
    if (posPct >= stops[stops.length - 1].pct) return stops[stops.length - 1].rgba;
    for (let i = 0; i < stops.length - 1; i++) {
      const a = stops[i], b = stops[i + 1];
      if (posPct >= a.pct && posPct <= b.pct) {
        const span = Math.max(0.001, b.pct - a.pct);
        const t = (posPct - a.pct) / span;
        return [
          a.rgba[0] + (b.rgba[0] - a.rgba[0]) * t,
          a.rgba[1] + (b.rgba[1] - a.rgba[1]) * t,
          a.rgba[2] + (b.rgba[2] - a.rgba[2]) * t,
          a.rgba[3] + (b.rgba[3] - a.rgba[3]) * t,
        ];
      }
    }
    return stops[0].rgba;
  };

  const rectsOverlap = (a, b) => !(a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom);

  const resolveEffectiveBackground = (el, elRect) => {
    const chain = [];
    let cur = el;
    let hasScrimOrGlass = false;
    while (cur && cur.nodeType === 1) {
      const cs = window.getComputedStyle(cur);
      const curRect = cur.getBoundingClientRect();
      const bg = parseRgba(cs.backgroundColor);
      const gradRgba = extractGradientRgbaAt(cs.backgroundImage, elRect, curRect);
      const hasBlur = (cs.backdropFilter && cs.backdropFilter !== 'none') ||
                      (cs.webkitBackdropFilter && cs.webkitBackdropFilter !== 'none');
      if (hasBlur || (bg && bg[3] >= 0.45) || (gradRgba && gradRgba[3] >= 0.35)) {
        hasScrimOrGlass = true;
      }
      chain.push({ bg, gradRgba });
      cur = cur.parentElement;
    }
    // Only consider sibling scrim/overlay layers that geometrically overlap this text element
    const scrimEls = Array.from(document.querySelectorAll('.hero-scrim, .slide-cover-scrim, [class*="scrim"], [class*="overlay"]'));
    let scrimColor = null;
    for (const sc of scrimEls) {
      if (!isVisible(sc)) continue;
      if (el.contains(sc) || sc.contains(el)) continue;
      const scRect = sc.getBoundingClientRect();
      if (!rectsOverlap(elRect, scRect)) continue;
      const scCs = window.getComputedStyle(sc);
      const g = extractGradientRgbaAt(scCs.backgroundImage, elRect, scRect) || parseRgba(scCs.backgroundColor);
      if (g && g[3] >= 0.12) {
        scrimColor = g;
        if (g[3] >= 0.25) hasScrimOrGlass = true;
        break;
      }
    }

    // Composite from root down to element
    let accum = [15, 23, 42, 1.0];
    const rootBg = parseRgba(window.getComputedStyle(document.body).backgroundColor);
    if (rootBg && rootBg[3] > 0.05) accum = [rootBg[0], rootBg[1], rootBg[2], 1.0];

    if (scrimColor) {
      accum = compositeOver(scrimColor, accum);
    }
    for (let i = chain.length - 1; i >= 0; i--) {
      if (chain[i].gradRgba && chain[i].gradRgba[3] > 0.02) {
        accum = compositeOver(chain[i].gradRgba, accum);
      }
      if (chain[i].bg && chain[i].bg[3] > 0.02) {
        accum = compositeOver(chain[i].bg, accum);
      }
    }
    return { rgba: accum, hasScrimOrGlass };
  };

  // =========================================================================
  // 1. Broken Image, Aspect Ratio Distortion & AP-19 Bleed Protection Metadata
  // =========================================================================
  const imgs = Array.from(document.querySelectorAll('img'));
  const pixelImgSamples = [];
  let checkedImages = 0;
  for (const img of imgs) {
    if (!isVisible(img)) continue;
    checkedImages++;
    const sel = getSelector(img);
    const src = img.currentSrc || img.getAttribute('src') || '';
    if (!img.complete || img.naturalWidth <= 0 || img.naturalHeight <= 0) {
      errors.push({
        code: 'BROKEN_IMAGE',
        category: 'media',
        selector: sel,
        message: `Image failed to load or has zero natural dimensions: ${src}`,
        details: { src, complete: img.complete, naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight },
      });
    } else {
      const rect = img.getBoundingClientRect();
      const cs = window.getComputedStyle(img);
      const natRatio = img.naturalWidth / img.naturalHeight;
      const renRatio = rect.width / Math.max(rect.height, 1);
      const distortion = Math.abs(renRatio - natRatio) / Math.max(natRatio, 0.01);
      if (cs.objectFit === 'fill' && distortion > 0.12) {
        errors.push({
          code: 'IMAGE_STRETCHED',
          category: 'media',
          selector: sel,
          _uid: ensureUid(img),
          message: `Raster image appears stretched (object-fit: fill, distortion ${(distortion * 100).toFixed(1)}%). Set object-fit: cover or contain.`,
          details: { naturalRatio: Number(natRatio.toFixed(3)), renderedRatio: Number(renRatio.toFixed(3)) },
        });
      }
      const isFullBleed = rect.width >= viewportW * 0.96 && rect.height >= viewportH * 0.96;
      if (!isFullBleed && rect.top < viewportH && rect.bottom > 0 && rect.width >= 40 && rect.height >= 40) {
        const hasVisibleEdgeStyle = (styleObj) => {
          if (!styleObj) return false;
          const bs = styleObj.boxShadow || 'none';
          if (bs !== 'none' && bs.length > 4) return true;
          const bw = parseFloat(styleObj.borderTopWidth || '0');
          const bc = parseRgba(styleObj.borderTopColor);
          if (bw >= 0.8 && bc && bc[3] > 0.04) return true;
          return false;
        };
        const parent = img.parentElement;
        const pCs = parent ? window.getComputedStyle(parent) : null;
        const pAfter = parent ? window.getComputedStyle(parent, '::after') : null;
        const hasProtection = hasVisibleEdgeStyle(cs) || hasVisibleEdgeStyle(pCs) || hasVisibleEdgeStyle(pAfter);
        pixelImgSamples.push({
          selector: sel,
          _uid: ensureUid(img),
          src,
          rect: { left: rect.left, top: rect.top, right: rect.right, bottom: rect.bottom },
          has_protection: hasProtection,
        });
      }
    }
  }

  // =========================================================================
  // 2. CSS background-image URL Check
  // =========================================================================
  const bgUrlsFound = new Set();
  const allEls = Array.from(document.querySelectorAll('*'));
  for (const el of allEls) {
    if (!isVisible(el)) continue;
    const bgImg = window.getComputedStyle(el).backgroundImage;
    if (!bgImg || bgImg === 'none' || !bgImg.includes('url(')) continue;
    const matches = [...bgImg.matchAll(/url\(["']?([^"')]+)["']?\)/g)];
    for (const m of matches) {
      const url = m[1];
      if (!url || url.startsWith('data:')) continue;
      bgUrlsFound.add(url);
      const status = networkStatusMap[url];
      if (status !== undefined && (status === 0 || status >= 400)) {
        errors.push({
          code: 'BROKEN_BG_IMAGE',
          category: 'media',
          selector: getSelector(el),
          message: `CSS background-image failed with status ${status}: ${url}`,
          details: { url, status },
        });
      }
    }
  }

  // =========================================================================
  // 3. Text Overflow, Safe-Margin Violation, Overlap & Contrast Check
  // =========================================================================
  const textBoxes = [];
  const pixelTextSamples = [];
  const usedFontFamilies = new Set();
  let checkedTextElements = 0;

  // Limit margin check to elements inside the primary viewport page (0 .. viewportH)
  for (const el of allEls) {
    if (!isVisible(el)) continue;
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'SVG', 'PATH', 'META', 'LINK'].includes(el.tagName)) continue;
    if (el.closest('[aria-hidden="true"]')) continue;

    // Check whether element owns direct non-empty text
    const directText = Array.from(el.childNodes)
      .filter((n) => n.nodeType === 3)
      .map((n) => n.textContent.trim())
      .join(' ')
      .trim();
    if (!directText) continue;

    const rect = el.getBoundingClientRect();
    // Skip slides below the first viewport fold when auditing multi-slide HTML in single-viewport mode
    if (rect.top >= viewportH + 4 || rect.bottom <= -4) continue;

    checkedTextElements++;
    const sel = getSelector(el);
    const uid = ensureUid(el);
    const cs = window.getComputedStyle(el);

    // 3a. Horizontal overflow check
    const isBlockLike = cs.display !== 'inline';
    if (isBlockLike && el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 2) {
      errors.push({
        code: 'TEXT_HORIZONTAL_OVERFLOW',
        category: 'layout',
        selector: sel,
        _uid: uid,
        message: `Text overflows container width (scrollWidth=${el.scrollWidth}px > clientWidth=${el.clientWidth}px).`,
        details: { text: directText.slice(0, 60), scrollWidth: el.scrollWidth, clientWidth: el.clientWidth },
      });
    }

    // 3b. Vertical clipped overflow check
    const clipsY = ['hidden', 'clip', 'auto', 'scroll'].includes(cs.overflowY);
    if (isBlockLike && clipsY && el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 3) {
      errors.push({
        code: 'TEXT_VERTICAL_OVERFLOW',
        category: 'layout',
        selector: sel,
        _uid: uid,
        message: `Text clipped vertically (scrollHeight=${el.scrollHeight}px > clientHeight=${el.clientHeight}px).`,
        details: { text: directText.slice(0, 60), scrollHeight: el.scrollHeight, clientHeight: el.clientHeight },
      });
    }

    // 3c. Canvas safe-margin check (6% of short edge)
    // Measure tight text range bounds so container padding doesn't falsely trigger
    const range = document.createRange();
    range.selectNodeContents(el);
    const tRect = range.getBoundingClientRect();
    const box = (tRect.width > 0 && tRect.height > 0) ? tRect : rect;

    const marginViolations = [];
    if (box.left < safeMarginPx - 1.5) marginViolations.push(`left=${box.left.toFixed(1)}px < ${safeMarginPx.toFixed(1)}px`);
    if (box.right > viewportW - safeMarginPx + 1.5) marginViolations.push(`right=${box.right.toFixed(1)}px > ${(viewportW - safeMarginPx).toFixed(1)}px`);
    if (box.top < safeMarginPx - 1.5) marginViolations.push(`top=${box.top.toFixed(1)}px < ${safeMarginPx.toFixed(1)}px`);
    if (box.bottom > viewportH - safeMarginPx + 1.5) marginViolations.push(`bottom=${box.bottom.toFixed(1)}px > ${(viewportH - safeMarginPx).toFixed(1)}px`);

    if (marginViolations.length > 0) {
      errors.push({
        code: 'SAFE_MARGIN_VIOLATION',
        category: 'layout',
        selector: sel,
        _uid: uid,
        message: `Text bounding box breaches ${safeMarginPct}% short-edge safe margin (${safeMarginPx.toFixed(1)}px): ${marginViolations.join(', ')}`,
        details: {
          text: directText.slice(0, 60),
          rect: { left: Number(box.left.toFixed(1)), top: Number(box.top.toFixed(1)), right: Number(box.right.toFixed(1)), bottom: Number(box.bottom.toFixed(1)) },
        },
      });
    }

    textBoxes.push({ el, sel, uid, text: directText.slice(0, 50), rect: box });

    // 3d. WCAG Contrast estimation (AP-02 is a blocking error)
    const primaryFont = (cs.fontFamily || '').split(',')[0].replace(/['"]/g, '').trim();
    if (primaryFont) usedFontFamilies.add(primaryFont);

    const fg = parseRgba(cs.color);
    if (fg) {
      const { rgba: bg, hasScrimOrGlass } = resolveEffectiveBackground(el, box);
      const compositedFg = compositeOver(fg, bg);
      const ratio = contrastRatio(compositedFg, bg);
      const fontSize = parseFloat(cs.fontSize) || 16;
      const fontWeight = parseInt(cs.fontWeight, 10) || 400;
      const isLargeText = fontSize >= 24 || (fontSize >= 18.66 && fontWeight >= 700);
      const minRatio = isLargeText ? 3.0 : 4.5;

      let alreadyFlaggedContrast = false;
      if (ratio < minRatio) {
        alreadyFlaggedContrast = true;
        errors.push({
          code: 'LOW_CONTRAST',
          category: 'accessibility',
          selector: sel,
          _uid: uid,
          message: `Estimated contrast ratio ${ratio.toFixed(2)}:1 is below WCAG AA ${minRatio}:1 (${isLargeText ? 'large' : 'normal'} text, AP-02).`,
          details: {
            text: directText.slice(0, 50),
            contrast_ratio: Number(ratio.toFixed(2)),
            required_ratio: minRatio,
            fg_color: cs.color,
            est_bg_rgb: bg.slice(0, 3).map((v) => Math.round(v)),
          },
        });
      }

      pixelTextSamples.push({
        selector: sel,
        _uid: uid,
        text: directText.slice(0, 50),
        rect: { left: box.left, top: box.top, right: box.right, bottom: box.bottom },
        fg_rgb: [Math.round(compositedFg[0]), Math.round(compositedFg[1]), Math.round(compositedFg[2])],
        is_large_text: isLargeText,
        min_ratio: minRatio,
        already_warned: alreadyFlaggedContrast,
      });

      if (!hasScrimOrGlass && imgs.length > 0) {
        // Check if text sits over a visible raster image without scrim/glass protection
        const overlapsImg = imgs.some((im) => {
          if (!isVisible(im)) return false;
          const ir = im.getBoundingClientRect();
          return !(box.right < ir.left || box.left > ir.right || box.bottom < ir.top || box.top > ir.bottom);
        });
        if (overlapsImg) {
          warnings.push({
            code: 'UNPROTECTED_TEXT_OVER_IMAGE',
            category: 'accessibility',
            selector: sel,
            _uid: uid,
            message: 'Text appears over an image region with low scrim opacity (< 0.25) and no glass capsule (AP-01).',
            details: { text: directText.slice(0, 50) },
          });
        }
      }

      // 3e-1. Refactoring UI §2.3 (AP-13): Grey text on saturated colored background
      const [, bgSat, bgLight] = rgbToHsl(bg);
      const [, fgSat, fgLight] = rgbToHsl(compositedFg);
      if (bgSat >= 0.30 && bgLight >= 0.18 && bgLight <= 0.82 && fgSat < 0.08 && fgLight >= 0.25 && fgLight <= 0.78) {
        warnings.push({
          code: 'GREY_ON_COLORED_BG',
          category: 'refactoring-ui',
          selector: sel,
          message: 'Neutral grey text detected on a colored background (Refactoring UI §2.3 / AP-13). Use a background-hue-tinted color instead.',
          details: { text: directText.slice(0, 50), fg_color: cs.color, est_bg_rgb: bg.slice(0, 3).map((v) => Math.round(v)) },
        });
      }

      // 3e-2. Refactoring UI §2.2 & §4.5 (AP-17): Proportional line-height & minimum UI font weight
      const lineHeightPx = parseFloat(cs.lineHeight);
      if (!Number.isNaN(lineHeightPx) && fontSize > 0) {
        const lhRatio = lineHeightPx / fontSize;
        if (fontSize >= 36 && lhRatio > 1.45) {
          warnings.push({
            code: 'HEADLINE_LOOSE_LEADING',
            category: 'refactoring-ui',
            selector: sel,
            _uid: uid,
            message: `Large display heading (${fontSize.toFixed(0)}px) has loose line-height ${lhRatio.toFixed(2)} (Refactoring UI §4.5 / AP-17 recommends 1.0–1.25).`,
            details: { text: directText.slice(0, 50), fontSize, lineHeightRatio: Number(lhRatio.toFixed(2)) },
          });
        }
        const isMultiline = box.height > lineHeightPx * 1.6;
        if (fontSize <= 18 && isMultiline && lhRatio < 1.35) {
          warnings.push({
            code: 'BODY_TIGHT_LEADING',
            category: 'refactoring-ui',
            selector: sel,
            _uid: uid,
            message: `Multi-line body text (${fontSize.toFixed(0)}px) has tight line-height ${lhRatio.toFixed(2)} (Refactoring UI §4.5 / AP-17 recommends 1.45–1.75).`,
            details: { text: directText.slice(0, 50), fontSize, lineHeightRatio: Number(lhRatio.toFixed(2)) },
          });
        }
      }

      if (fontSize <= 20 && fontWeight < 400) {
        warnings.push({
          code: 'ULTRA_THIN_WEIGHT',
          category: 'refactoring-ui',
          selector: sel,
          _uid: uid,
          message: `UI text uses thin weight ${fontWeight} (< 400), harming legibility (Refactoring UI §2.2 / AP-17).`,
          details: { text: directText.slice(0, 50), fontSize, fontWeight },
        });
      }

      // 3e-3. Refactoring UI §4.3 (AP-04): Line measure check on multi-line paragraphs
      if (el.tagName === 'P' && directText.length >= 40 && fontSize <= 22) {
        const cjkCount = (directText.match(/[\u4e00-\u9fff]/g) || []).length;
        const isMostlyCjk = cjkCount / Math.max(directText.length, 1) > 0.45;
        const estCharsPerLine = isMostlyCjk ? (box.width / fontSize) : (box.width / (fontSize * 0.52));
        const maxChars = isMostlyCjk ? 44 : 78;
        if (estCharsPerLine > maxChars) {
          warnings.push({
            code: 'LINE_MEASURE_TOO_WIDE',
            category: 'refactoring-ui',
            selector: sel,
            _uid: uid,
            message: `Paragraph line width (~${Math.round(estCharsPerLine)} chars) exceeds readable measure (Refactoring UI §4.3 / AP-04). Cap max-width <= 65ch.`,
            details: { text: directText.slice(0, 50), est_chars_per_line: Math.round(estCharsPerLine), max_recommended: maxChars },
          });
        }
      }
    }
  }

  // =========================================================================
  // 4. Refactoring UI §7.3 (AP-14): Icon Over-Scaling Detection
  // =========================================================================
  const svgs = Array.from(document.querySelectorAll('svg'));
  let checkedSvgs = 0;
  for (const svg of svgs) {
    if (!isVisible(svg)) continue;
    const rect = svg.getBoundingClientRect();
    if (rect.top >= viewportH + 4 || rect.bottom <= -4) continue;
    checkedSvgs++;
    const vb = svg.getAttribute('viewBox') || '';
    const nums = vb.trim().split(/[\s,]+/).map(Number).filter((n) => !Number.isNaN(n));
    if (nums.length === 4) {
      const intrinsicMax = Math.max(nums[2], nums[3]);
      const renderedMax = Math.max(rect.width, rect.height);
      if (intrinsicMax > 0 && intrinsicMax <= 32 && renderedMax > 56) {
        warnings.push({
          code: 'ICON_OVERSCALED',
          category: 'refactoring-ui',
          selector: getSelector(svg),
          _uid: ensureUid(svg),
          message: `Small UI icon (viewBox ${nums[2]}x${nums[3]}) scaled to ${Math.round(rect.width)}x${Math.round(rect.height)}px (Refactoring UI §7.3 / AP-14). Keep icon 18–24px inside a tinted badge container.`,
          details: { viewBox: vb, rendered: { width: Math.round(rect.width), height: Math.round(rect.height) } },
        });
      }
      // AP-10: Small UI icons should inherit currentColor rather than hardcoding hex colors
      if (intrinsicMax > 0 && intrinsicMax <= 32) {
        const markup = svg.outerHTML || '';
        const hasCurrentColor = /currentColor/i.test(markup);
        const hasHardcodedHex = /(?:fill|stroke)\s*=\s*["']#[0-9a-fA-F]{3,6}["']/.test(markup);
        if (!hasCurrentColor && hasHardcodedHex) {
          warnings.push({
            code: 'ICON_HARDCODED_COLOR',
            category: 'refactoring-ui',
            selector: getSelector(svg),
            message: 'Inline UI icon uses hardcoded hex fill/stroke instead of currentColor (AP-10).',
            details: { viewBox: vb },
          });
        }
      }
    }
  }

  // AP-06: Font family discipline (Display + Sans + optional Mono <= 3)
  if (usedFontFamilies.size > 3) {
    warnings.push({
      code: 'TOO_MANY_FONT_FAMILIES',
      category: 'typography',
      selector: 'document',
      message: `Detected ${usedFontFamilies.size} distinct primary font families (${Array.from(usedFontFamilies).join(', ')}). Keep to <= 2 display/body families + optional mono (AP-06).`,
      details: { font_families: Array.from(usedFontFamilies) },
    });
  }

  // AP-18: Single Primary CTA discipline per viewport frame
  const primaryCtas = Array.from(document.querySelectorAll('[data-slot="cta"], .btn-primary, .cta-btn, .cta-pill')).filter((el) => {
    if (!isVisible(el)) return false;
    const r = el.getBoundingClientRect();
    return r.top < viewportH + 4 && r.bottom > -4;
  });
  if (primaryCtas.length > 1) {
    warnings.push({
      code: 'MULTIPLE_PRIMARY_CTAS',
      category: 'refactoring-ui',
      selector: primaryCtas.map(getSelector).join(', '),
      message: `Found ${primaryCtas.length} primary CTA elements in one frame (AP-18 allows at most 1 Primary CTA).`,
      details: { count: primaryCtas.length },
    });
  }

  // Multi-slide detection hint
  const slidePages = Array.from(document.querySelectorAll('.slide-page[data-slide]'));
  const hiddenSlidesCount = slidePages.filter((sp) => {
    const r = sp.getBoundingClientRect();
    return isVisible(sp) && (r.top >= viewportH + 4 || r.bottom <= -4);
  }).length;

  // 3e. Text-to-Text Overlap Check
  for (let i = 0; i < textBoxes.length; i++) {
    for (let j = i + 1; j < textBoxes.length; j++) {
      const a = textBoxes[i];
      const b = textBoxes[j];
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const xOverlap = Math.max(0, Math.min(a.rect.right, b.rect.right) - Math.max(a.rect.left, b.rect.left));
      const yOverlap = Math.max(0, Math.min(a.rect.bottom, b.rect.bottom) - Math.max(a.rect.top, b.rect.top));
      const interArea = xOverlap * yOverlap;
      if (interArea <= 0) continue;
      const areaA = Math.max(1, a.rect.width * a.rect.height);
      const areaB = Math.max(1, b.rect.width * b.rect.height);
      const overlapRatio = interArea / Math.min(areaA, areaB);
      if (overlapRatio > 0.15) {
        errors.push({
          code: 'TEXT_OVERLAP',
          category: 'layout',
          selector: `${a.sel} <-> ${b.sel}`,
          _uid: b.uid,
          _uid_a: a.uid,
          message: `Text elements overlap by ${(overlapRatio * 100).toFixed(1)}%.`,
          details: { a: a.text, b: b.text, overlap_ratio: Number(overlapRatio.toFixed(3)) },
        });
      }
    }
  }

  return {
    status: errors.length === 0 ? 'PASS' : 'FAIL',
    viewport: {
      width: viewportW,
      height: viewportH,
      safe_margin_pct: safeMarginPct,
      safe_margin_px: Number(safeMarginPx.toFixed(1)),
    },
    summary: {
      error_count: errors.length,
      warning_count: warnings.length,
      checked_images: checkedImages,
      checked_svgs: checkedSvgs,
      checked_bg_urls: bgUrlsFound.size,
      checked_text_elements: checkedTextElements,
      font_families_count: usedFontFamilies.size,
      total_slides_in_doc: slidePages.length,
      unaudited_slides_below_fold: hiddenSlidesCount,
    },
    bg_urls: Array.from(bgUrlsFound),
    _pixel_text_samples: pixelTextSamples,
    _pixel_img_samples: pixelImgSamples,
    errors,
    warnings,
  };
}
"""


# ---------------------------------------------------------------------------
# M06: Pixel-Level Contrast Sampling & AP-19 Image Bleed Detection
# ---------------------------------------------------------------------------
def _rgb_rel_lum(rgb: Tuple[float, float, float]) -> float:
    vals = []
    for c in rgb:
        v = max(0.0, min(255.0, c)) / 255.0
        vals.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def _wcag_ratio(rgb1: Tuple[float, float, float], rgb2: Tuple[float, float, float]) -> float:
    l1, l2 = _rgb_rel_lum(rgb1), _rgb_rel_lum(rgb2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _rgb_to_lab_np(rgb: Tuple[float, float, float]) -> Tuple[float, float, float]:
    def lin(c: float) -> float:
        v = max(0.0, min(255.0, c)) / 255.0
        return ((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92

    r, g, b = lin(rgb[0]), lin(rgb[1]), lin(rgb[2])
    x = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047
    y = (r * 0.2126729 + g * 0.7151522 + b * 0.0721750)
    z = (r * 0.0193339 + g * 0.1191920 + b * 0.9503041) / 1.08883
    f = lambda t: t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)
    fx, fy, fz = f(x), f(y), f(z)
    return 116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)


def _delta_e(rgb1: Tuple[float, float, float], rgb2: Tuple[float, float, float]) -> float:
    l1, a1, b1 = _rgb_to_lab_np(rgb1)
    l2, a2, b2 = _rgb_to_lab_np(rgb2)
    return math.sqrt((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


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

        fg = tuple(float(c) for c in item["fg_rgb"])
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
        med_rgb = tuple(float(v) for v in np.median(bg_pixels, axis=0))
        med_ratio = _wcag_ratio(fg, med_rgb)

        lumas = 0.2126 * bg_pixels[:, 0] + 0.7152 * bg_pixels[:, 1] + 0.0722 * bg_pixels[:, 2]
        luma_std = float(np.std(lumas))
        fg_luma = 0.2126 * fg[0] + 0.7152 * fg[1] + 0.0722 * fg[2]
        q_idx = int(np.argsort(lumas)[int(len(lumas) * (0.85 if fg_luma > 128 else 0.15))])
        extreme_rgb = tuple(float(v) for v in bg_pixels[q_idx])
        extreme_ratio = _wcag_ratio(fg, extreme_rgb)

        if med_ratio < min_ratio - 0.15:
            report["warnings"].append({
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
            })
        elif luma_std > 38.0 and extreme_ratio < min_ratio * 0.72:
            report["warnings"].append({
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
            })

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

        if y0 - gap - band >= 0 and y0 + gap + band < y1:
            out_s = arr[y0 - gap - band : y0 - gap, x0 + band : x1 - band].reshape(-1, 3)
            in_s = arr[y0 + gap : y0 + gap + band, x0 + band : x1 - band].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(_delta_e(tuple(np.median(in_s, axis=0)), tuple(np.median(out_s, axis=0))))
        if y1 + gap + band <= H and y1 - gap - band > y0:
            out_s = arr[y1 + gap : y1 + gap + band, x0 + band : x1 - band].reshape(-1, 3)
            in_s = arr[y1 - gap - band : y1 - gap, x0 + band : x1 - band].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(_delta_e(tuple(np.median(in_s, axis=0)), tuple(np.median(out_s, axis=0))))
        if x0 - gap - band >= 0 and x0 + gap + band < x1:
            out_s = arr[y0 + band : y1 - band, x0 - gap - band : x0 - gap].reshape(-1, 3)
            in_s = arr[y0 + band : y1 - band, x0 + gap : x0 + gap + band].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(_delta_e(tuple(np.median(in_s, axis=0)), tuple(np.median(out_s, axis=0))))
        if x1 + gap + band <= W and x1 - gap - band > x0:
            out_s = arr[y0 + band : y1 - band, x1 + gap : x1 + gap + band].reshape(-1, 3)
            in_s = arr[y0 + band : y1 - band, x1 - gap - band : x1 - gap].reshape(-1, 3)
            if len(out_s) > 4 and len(in_s) > 4:
                edge_deltas.append(_delta_e(tuple(np.median(in_s, axis=0)), tuple(np.median(out_s, axis=0))))

        if edge_deltas:
            bleed_edges = sum(1 for d in edge_deltas if d < 6.5)
            mean_de = float(np.mean(edge_deltas))
            if bleed_edges >= 2 or mean_de < 5.0:
                report["warnings"].append({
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
                })

    report["summary"]["pixel_contrast_checked"] = pixel_contrast_checked
    report["summary"]["pixel_bleed_checked"] = pixel_bleed_checked
    report["summary"]["warning_count"] = len(report["warnings"])


# ---------------------------------------------------------------------------
# M10: Automated Self-Healing (Auto-Fix) Loop
# ---------------------------------------------------------------------------
HEALABLE_WARNING_CODES = {
    "PIXEL_LOW_CONTRAST",
    "PIXEL_HIGH_VARIANCE_BG",
    "UNPROTECTED_TEXT_OVER_IMAGE",
    "AP19_IMAGE_BLEED",
    "HEADLINE_LOOSE_LEADING",
    "BODY_TIGHT_LEADING",
    "ULTRA_THIN_WEIGHT",
    "LINE_MEASURE_TOO_WIDE",
    "ICON_OVERSCALED",
}

AUTO_FIX_JS = r"""
({ issues, safeMarginPct, viewportW, viewportH }) => {
  const safeMarginPx = Math.min(viewportW, viewportH) * (safeMarginPct / 100.0);
  const actions = [];
  const touched = new Set();

  const relLum = ([r, g, b]) => {
    const lin = [r, g, b].map((c) => {
      const v = Math.max(0, Math.min(255, c)) / 255.0;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
  };

  const findEl = (uid) => (uid ? document.querySelector(`[data-ads-uid="${uid}"]`) : null);

  for (const issue of issues) {
    const code = issue.code;
    const uid = issue._uid;
    const el = findEl(uid);
    if (!el) continue;

    const dedupKey = `${uid}:${code}`;
    if (touched.has(dedupKey)) continue;
    touched.add(dedupKey);

    const cs = window.getComputedStyle(el);
    const fs = parseFloat(cs.fontSize) || 16;

    if (code === 'IMAGE_STRETCHED') {
      el.style.objectFit = 'cover';
      actions.push({ code, selector: issue.selector, action: 'set object-fit: cover' });
    } else if (code === 'TEXT_HORIZONTAL_OVERFLOW') {
      const nextFs = Math.max(12, Math.round(fs * 0.86 * 10) / 10);
      el.style.fontSize = `${nextFs}px`;
      el.style.overflowWrap = 'anywhere';
      el.style.wordBreak = 'break-word';
      el.style.minWidth = '0';
      if (cs.whiteSpace === 'nowrap') el.style.whiteSpace = 'normal';
      actions.push({ code, selector: issue.selector, action: `shrink font-size ${fs}px -> ${nextFs}px & wrap text` });
    } else if (code === 'TEXT_VERTICAL_OVERFLOW') {
      const nextFs = Math.max(12, Math.round(fs * 0.85 * 10) / 10);
      el.style.fontSize = `${nextFs}px`;
      const lhPx = parseFloat(cs.lineHeight);
      if (!Number.isNaN(lhPx) && fs > 0) {
        const nextLh = Math.max(1.15, Math.round((lhPx / fs) * 0.94 * 100) / 100);
        el.style.lineHeight = String(nextLh);
      }
      if (cs.overflowY === 'hidden' || cs.overflowY === 'clip') {
        el.style.maxHeight = 'none';
        if (cs.height && cs.height !== 'auto') el.style.height = 'auto';
      }
      actions.push({ code, selector: issue.selector, action: `shrink font-size ${fs}px -> ${nextFs}px & relax clipped height` });
    } else if (code === 'SAFE_MARGIN_VIOLATION') {
      const rect = el.getBoundingClientRect();
      const pad = Math.ceil(safeMarginPx + 4);
      const pos = cs.position;
      const changes = [];
      if (pos === 'absolute' || pos === 'fixed') {
        if (rect.left < safeMarginPx) {
          el.style.left = `${pad}px`;
          changes.push(`left=${pad}px`);
        }
        if (rect.top < safeMarginPx) {
          el.style.top = `${pad}px`;
          changes.push(`top=${pad}px`);
        }
        if (rect.right > viewportW - safeMarginPx) {
          const maxW = Math.max(120, Math.floor(viewportW - 2 * pad));
          el.style.right = `${pad}px`;
          el.style.maxWidth = `${maxW}px`;
          changes.push(`right=${pad}px, maxWidth=${maxW}px`);
        }
        if (rect.bottom > viewportH - safeMarginPx) {
          el.style.bottom = `${pad}px`;
          if (rect.top >= safeMarginPx) {
            el.style.top = 'auto';
          } else {
            const nextFs = Math.max(12, Math.round(fs * 0.88 * 10) / 10);
            el.style.fontSize = `${nextFs}px`;
          }
          changes.push(`bottom=${pad}px`);
        }
      } else {
        el.style.boxSizing = 'border-box';
        if (rect.left < safeMarginPx) {
          const delta = Math.ceil(safeMarginPx - rect.left + 4);
          const curMl = parseFloat(cs.marginLeft) || 0;
          el.style.marginLeft = `${curMl + delta}px`;
          changes.push(`marginLeft+=${delta}px`);
        }
        if (rect.right > viewportW - safeMarginPx) {
          const maxW = Math.max(120, Math.floor(viewportW - 2 * pad));
          el.style.maxWidth = `${maxW}px`;
          const delta = Math.ceil(rect.right - (viewportW - safeMarginPx) + 4);
          const curMr = parseFloat(cs.marginRight) || 0;
          el.style.marginRight = `${curMr + delta}px`;
          changes.push(`maxWidth=${maxW}px, marginRight+=${delta}px`);
        }
        if (rect.top < safeMarginPx) {
          const delta = Math.ceil(safeMarginPx - rect.top + 4);
          const curMt = parseFloat(cs.marginTop) || 0;
          el.style.marginTop = `${curMt + delta}px`;
          changes.push(`marginTop+=${delta}px`);
        }
        if (rect.bottom > viewportH - safeMarginPx) {
          const nextFs = Math.max(12, Math.round(fs * 0.88 * 10) / 10);
          el.style.fontSize = `${nextFs}px`;
          const curMb = parseFloat(cs.marginBottom) || 0;
          el.style.marginBottom = `${curMb + 8}px`;
          changes.push(`fontSize->${nextFs}px`);
        }
      }
      if (changes.length) {
        actions.push({ code, selector: issue.selector, action: `nudge into safe margin (${changes.join(', ')})` });
      }
    } else if (code === 'LOW_CONTRAST') {
      const estBg = (issue.details && issue.details.est_bg_rgb) || [15, 23, 42];
      const bgLum = relLum(estBg);
      if (bgLum < 0.35) {
        el.style.color = '#F8FAFC';
        actions.push({ code, selector: issue.selector, action: 'set high-contrast light text #F8FAFC' });
      } else if (bgLum > 0.55) {
        el.style.color = '#0F172A';
        actions.push({ code, selector: issue.selector, action: 'set high-contrast dark text #0F172A' });
      } else {
        el.style.backgroundColor = 'rgba(7, 11, 20, 0.86)';
        el.style.color = '#F8FAFC';
        el.style.padding = '6px 12px';
        el.style.borderRadius = '8px';
        actions.push({ code, selector: issue.selector, action: 'apply dark frosted contrast pill + #F8FAFC' });
      }
    } else if (code === 'PIXEL_LOW_CONTRAST' || code === 'PIXEL_HIGH_VARIANCE_BG' || code === 'UNPROTECTED_TEXT_OVER_IMAGE') {
      const fgRgb = (issue.details && issue.details.fg_rgb) || [248, 250, 252];
      const fgLum = relLum(fgRgb);
      if (cs.display === 'inline') el.style.display = 'inline-block';
      if (fgLum < 0.30) {
        el.style.backgroundColor = 'rgba(248, 250, 252, 0.92)';
        el.style.color = '#0F172A';
      } else {
        el.style.backgroundColor = 'rgba(7, 11, 20, 0.86)';
        el.style.color = '#F8FAFC';
      }
      el.style.backdropFilter = 'blur(8px)';
      el.style.padding = '6px 14px';
      el.style.borderRadius = '10px';
      el.style.width = 'fit-content';
      actions.push({ code, selector: issue.selector, action: 'apply frosted backdrop scrim capsule for pixel-level WCAG AA' });
    } else if (code === 'TEXT_OVERLAP') {
      const elA = findEl(issue._uid_a);
      const rB = el.getBoundingClientRect();
      const rA = elA ? elA.getBoundingClientRect() : null;
      const yOverlap = rA ? Math.max(8, Math.ceil(Math.min(rA.bottom, rB.bottom) - Math.max(rA.top, rB.top)) + 12) : 20;
      if (cs.position === 'absolute' || cs.position === 'fixed') {
        const curTop = parseFloat(cs.top) || rB.top;
        el.style.top = `${Math.round(curTop + yOverlap)}px`;
      } else {
        const curMt = parseFloat(cs.marginTop) || 0;
        el.style.marginTop = `${Math.round(curMt + yOverlap)}px`;
      }
      const nextFs = Math.max(12, Math.round(fs * 0.92 * 10) / 10);
      el.style.fontSize = `${nextFs}px`;
      actions.push({ code, selector: issue.selector, action: `separate overlapping text by +${yOverlap}px & font-size -> ${nextFs}px` });
    } else if (code === 'AP19_IMAGE_BLEED') {
      el.style.border = '1px solid rgba(148, 163, 184, 0.34)';
      el.style.boxShadow = 'inset 0 0 0 1px rgba(148, 163, 184, 0.30), 0 0 0 1px rgba(148, 163, 184, 0.24)';
      actions.push({ code, selector: issue.selector, action: 'apply AP-19 1px subtle border & inset ring' });
    } else if (code === 'HEADLINE_LOOSE_LEADING') {
      el.style.lineHeight = '1.15';
      actions.push({ code, selector: issue.selector, action: 'tighten headline line-height -> 1.15' });
    } else if (code === 'BODY_TIGHT_LEADING') {
      el.style.lineHeight = '1.55';
      actions.push({ code, selector: issue.selector, action: 'relax body line-height -> 1.55' });
    } else if (code === 'ULTRA_THIN_WEIGHT') {
      el.style.fontWeight = '400';
      actions.push({ code, selector: issue.selector, action: 'raise font-weight -> 400' });
    } else if (code === 'LINE_MEASURE_TOO_WIDE') {
      el.style.maxWidth = '60ch';
      actions.push({ code, selector: issue.selector, action: 'cap paragraph max-width -> 60ch' });
    } else if (code === 'ICON_OVERSCALED') {
      el.style.width = '36px';
      el.style.height = '36px';
      actions.push({ code, selector: issue.selector, action: 'cap UI icon size -> 36x36px' });
    }
  }

  return actions;
}
"""


def _strip_internal_uids(report: Dict[str, Any]) -> None:
    for bucket in ("errors", "warnings"):
        for item in report.get(bucket, []):
            item.pop("_uid", None)
            item.pop("_uid_a", None)


def _run_audit_pass(
    page,
    width: int,
    height: int,
    scale: float,
    safe_margin_pct: float,
    ratio_tag: str,
    network_status: Dict[str, int],
    failed_requests: List[Dict[str, Any]],
) -> Tuple[Dict[str, Any], bytes]:
    report: Dict[str, Any] = page.evaluate(
        AUDIT_JS,
        {
            "safeMarginPct": safe_margin_pct,
            "viewportW": width,
            "viewportH": height,
            "networkStatusMap": network_status,
        },
    )

    for bg_url in report.get("bg_urls", []):
        parsed = urlparse(bg_url)
        if parsed.scheme == "file":
            local_p = Path(unquote(parsed.path))
            if not local_p.exists():
                report["errors"].append(
                    {
                        "code": "BROKEN_LOCAL_BG_IMAGE",
                        "category": "media",
                        "selector": "css-background",
                        "message": f"Local CSS background-image file does not exist: {local_p}",
                        "details": {"url": bg_url},
                    }
                )
    report["viewport"]["device_scale_factor"] = scale
    report["ratio"] = ratio_tag
    report["network_notes"] = [
        fr for fr in failed_requests if fr.get("resource_type") not in ("image", "media")
    ]
    for fr in failed_requests:
        if fr.get("resource_type") == "image":
            already = any(
                e.get("details", {}).get("src") == fr["url"] or e.get("details", {}).get("url") == fr["url"]
                for e in report["errors"]
            )
            if not already:
                report["errors"].append(
                    {
                        "code": "IMAGE_REQUEST_FAILED",
                        "category": "media",
                        "selector": "network",
                        "message": f"Image request failed: {fr['url']} ({fr.get('failure')})",
                        "details": fr,
                    }
                )
    report["summary"]["error_count"] = len(report["errors"])
    report["status"] = "PASS" if report["summary"]["error_count"] == 0 else "FAIL"

    viewport_png_bytes = page.screenshot(type="png", full_page=False)
    run_pixel_level_audit(
        png_bytes=viewport_png_bytes,
        logical_w=width,
        logical_h=height,
        report=report,
    )
    return report, viewport_png_bytes



def audit_and_render_single(
    browser,
    input_path: Path,
    width: int,
    height: int,
    scale: float,
    safe_margin_pct: float,
    brand_tokens: Optional[Dict[str, Any]],
    query_string: Optional[str],
    export_formats: List[str],
    force_export: bool,
    out_dir: Path,
    file_prefix: str,
    ratio_tag: str,
    full_page: bool,
    timeout_ms: int,
    auto_fix: bool = False,
    max_fix_rounds: int = 3,
    fixed_html_out: Optional[Path] = None,
) -> Dict[str, Any]:
    context = browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=scale,
    )
    page = context.new_page()

    network_status: Dict[str, int] = {}
    failed_requests: List[Dict[str, Any]] = []

    def on_response(resp) -> None:
        network_status[resp.url] = resp.status

    def on_request_failed(req) -> None:
        network_status[req.url] = 0
        failed_requests.append({"url": req.url, "resource_type": req.resource_type, "failure": req.failure})

    page.on("response", on_response)
    page.on("requestfailed", on_request_failed)

    file_url = input_path.resolve().as_uri()
    if query_string:
        qs = query_string.lstrip("?")
        file_url = f"{file_url}?{qs}"

    # Navigate and wait gracefully for networkidle + fonts
    page.goto(file_url, wait_until="domcontentloaded", timeout=timeout_ms)
    try:
        page.wait_for_load_state("networkidle", timeout=min(timeout_ms, 5000))
    except Exception:
        # Offline/external CDN timeouts shouldn't block local deterministic templates
        pass

    # Optional Brand Token runtime injection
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

    # Wait for webfonts and layout settle
    page.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve())")
    page.wait_for_timeout(150)

    # Run automated DOM + pixel-level visual audit
    report, viewport_png_bytes = _run_audit_pass(
        page=page,
        width=width,
        height=height,
        scale=scale,
        safe_margin_pct=safe_margin_pct,
        ratio_tag=ratio_tag,
        network_status=network_status,
        failed_requests=failed_requests,
    )

    # M10: Optional multi-round Auto-Fix self-healing loop
    if auto_fix:
        initial_errors = report["summary"]["error_count"]
        initial_warnings = report["summary"]["warning_count"]
        fix_trace: List[Dict[str, Any]] = []

        for round_idx in range(1, max(1, max_fix_rounds) + 1):
            actionable = list(report["errors"]) + [
                w for w in report["warnings"] if w.get("code") in HEALABLE_WARNING_CODES
            ]
            if not actionable:
                break

            err_before = report["summary"]["error_count"]
            warn_before = report["summary"]["warning_count"]
            applied = page.evaluate(
                AUTO_FIX_JS,
                {
                    "issues": actionable,
                    "safeMarginPct": safe_margin_pct,
                    "viewportW": width,
                    "viewportH": height,
                },
            )
            if not applied:
                break

            # Flush layout + paint before re-auditing
            page.evaluate(
                "() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))"
            )
            page.wait_for_timeout(60)

            report, viewport_png_bytes = _run_audit_pass(
                page=page,
                width=width,
                height=height,
                scale=scale,
                safe_margin_pct=safe_margin_pct,
                ratio_tag=ratio_tag,
                network_status=network_status,
                failed_requests=failed_requests,
            )
            fix_trace.append(
                {
                    "round": round_idx,
                    "actions_applied": applied,
                    "errors_before": err_before,
                    "errors_after": report["summary"]["error_count"],
                    "warnings_before": warn_before,
                    "warnings_after": report["summary"]["warning_count"],
                }
            )

        healed_path_str: Optional[str] = None
        if fixed_html_out is not None:
            page.evaluate(
                "() => document.querySelectorAll('[data-ads-uid]').forEach((el) => el.removeAttribute('data-ads-uid'))"
            )
            serialized = "<!DOCTYPE html>\n" + page.evaluate("() => document.documentElement.outerHTML")
            fixed_html_out.parent.mkdir(parents=True, exist_ok=True)
            fixed_html_out.write_text(serialized, encoding="utf-8")
            healed_path_str = str(fixed_html_out.resolve())

        report["auto_fix"] = {
            "enabled": True,
            "rounds_executed": len(fix_trace),
            "initial_errors": initial_errors,
            "final_errors": report["summary"]["error_count"],
            "initial_warnings": initial_warnings,
            "final_warnings": report["summary"]["warning_count"],
            "healed": report["summary"]["error_count"] == 0 and (
                initial_errors > 0 or report["summary"]["warning_count"] < initial_warnings
            ),
            "fixed_html_path": healed_path_str,
            "trace": fix_trace,
        }

    _strip_internal_uids(report)

    # Single-pass export: export immediately on the same loaded page if forced (--export) or audit passed (--auto-export)
    exports: List[Dict[str, Any]] = []
    should_export = bool(export_formats) and (force_export or report["status"] == "PASS")
    if should_export:
        out_dir.mkdir(parents=True, exist_ok=True)
        safe_ratio = ratio_tag.replace(":", "x")
        stem = f"{file_prefix}_{safe_ratio}_{width}x{height}"

        if "png" in export_formats:
            png_path = out_dir / f"{stem}_@{int(scale) if scale.is_integer() else scale}x.png"
            if not full_page:
                png_path.write_bytes(viewport_png_bytes)
            else:
                page.screenshot(path=str(png_path), full_page=True, type="png")
            exports.append(
                {
                    "format": "png",
                    "ratio": ratio_tag,
                    "logical_size": f"{width}x{height}",
                    "pixel_size": f"{int(width * scale)}x{int(height * scale)}",
                    "path": str(png_path.resolve()),
                }
            )

        if "pdf" in export_formats:
            pdf_path = out_dir / f"{stem}.pdf"
            page.emulate_media(media="screen")
            page.pdf(
                path=str(pdf_path),
                width=f"{width}px",
                height=f"{height}px",
                print_background=True,
                margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
                prefer_css_page_size=False,
            )
            exports.append(
                {
                    "format": "pdf",
                    "ratio": ratio_tag,
                    "logical_size": f"{width}x{height}",
                    "vector_preserved": True,
                    "path": str(pdf_path.resolve()),
                }
            )

    report["exports"] = exports
    context.close()
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render HTML/SVG designs via Playwright, execute DOM visual audit, and export @2x PNG / vector PDF."
    )
    parser.add_argument("input", type=Path, help="Path to HTML or SVG design file")
    parser.add_argument("--size", type=str, default="1920x1080", help="Target viewport WxH (default: 1920x1080)")
    parser.add_argument("--scale", "--dpr", dest="scale", type=float, default=2.0, help="Device scale factor for HiDPI export (default: 2.0)")
    parser.add_argument("--brand", type=str, default=None, help="Optional brand token preset name or JSON file path")
    parser.add_argument("--query-string", type=str, default=None, help="Optional URL query string (e.g. 'slide=1')")
    parser.add_argument("--export", type=str, default=None, help="Export formats comma-separated: png, pdf, pptx, or png,pdf,pptx (forces export even on audit warnings/errors)")
    parser.add_argument("--auto-export", action="store_true", help="Automatically export PNG if audit passes with 0 errors")
    parser.add_argument(
        "--multi-size",
        nargs="?",
        const="16:9,9:16,3:4",
        default=None,
        help="Batch render multi-size extension set (default: 16:9,9:16,3:4)",
    )
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory for exported files (default: <input_dir>/exports)")
    parser.add_argument("--prefix", type=str, default=None, help="Filename prefix for exports")
    parser.add_argument("--safe-margin-pct", type=float, default=6.0, help="Short-edge safe margin percentage (default: 6.0)")
    parser.add_argument("--all-slides", action="store_true", help="Auto-detect .slide-page[data-slide] elements and audit/export every slide individually")
    parser.add_argument("--full-page", action="store_true", help="Capture full scrollable page for PNG export")
    parser.add_argument("--timeout-ms", type=int, default=15000, help="Navigation timeout in ms")
    parser.add_argument("--report-out", type=Path, default=None, help="Optional path to save audit JSON report")
    parser.add_argument("--auto-fix", action="store_true", help="Enable M10 multi-round self-healing Auto-Fix loop for overflow, safe margins, contrast, scrims & AP-19 bleed")
    parser.add_argument("--max-fix-rounds", type=int, default=3, help="Max Auto-Fix iterations per view (default: 3)")
    parser.add_argument("--fixed-html-out", type=Path, default=None, help="Optional path to save the self-healed HTML output when --auto-fix is enabled")
    parser.add_argument("--strict", action="store_true", help="Exit with code 2 if any audit run has errors")
    parser.add_argument("--fail-on-warn", action="store_true", help="With --strict, also exit with code 2 if any warnings exist")
    args = parser.parse_args()

    input_path = args.input.expanduser().resolve()
    if not input_path.exists():
        print(json.dumps({"status": "ERROR", "message": f"Input file not found: {input_path}"}, ensure_ascii=False), file=sys.stderr)
        return 1

    brand_tokens = load_brand_tokens(args.brand)
    out_dir = (args.out_dir.expanduser().resolve() if args.out_dir else input_path.parent / "exports")
    prefix = args.prefix or input_path.stem

    # Determine target viewports
    targets: List[Tuple[str, int, int]] = []
    if args.multi_size:
        for item in [s.strip() for s in args.multi_size.split(",") if s.strip()]:
            if item in MULTI_SIZE_PRESETS:
                w, h = MULTI_SIZE_PRESETS[item]
                targets.append((item, w, h))
            else:
                w, h = parse_size(item)
                targets.append((item, w, h))
    else:
        w, h = parse_size(args.size)
        targets.append((args.size, w, h))

    # Determine export behavior
    explicit_formats: List[str] = []
    if args.export:
        explicit_formats = [f.strip().lower() for f in args.export.split(",") if f.strip()]
    elif args.auto_export or args.multi_size:
        explicit_formats = ["png"]
    force_export = bool(args.export)

    runs: List[Dict[str, Any]] = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
        except Exception:
            browser = p.chromium.launch(channel="chromium", headless=True)
        try:
            # Optional --all-slides discovery for multi-slide decks
            slide_ids: List[Optional[str]] = [None]
            if args.all_slides:
                probe_ctx = browser.new_context(viewport={"width": targets[0][1], "height": targets[0][2]})
                probe_page = probe_ctx.new_page()
                probe_page.goto(input_path.as_uri(), wait_until="domcontentloaded", timeout=args.timeout_ms)
                found_slides = probe_page.evaluate(
                    "() => Array.from(document.querySelectorAll('.slide-page[data-slide]')).map((el) => el.getAttribute('data-slide'))"
                )
                probe_ctx.close()
                if found_slides:
                    slide_ids = found_slides

            for ratio_tag, w, h in targets:
                for slide_id in slide_ids:
                    qs = args.query_string
                    run_prefix = prefix
                    run_ratio = ratio_tag
                    run_formats = list(explicit_formats)
                    if slide_id is not None:
                        qs = f"{qs}&slide={slide_id}" if qs else f"slide={slide_id}"
                        run_prefix = f"{prefix}_slide{slide_id}"
                        run_ratio = f"{ratio_tag}_slide{slide_id}"
                        # Export full multi-page PDF/PPTX once after individual slide PNGs
                        run_formats = [f for f in explicit_formats if f not in ("pdf", "pptx")]

                    report = audit_and_render_single(
                        browser=browser,
                        input_path=input_path,
                        width=w,
                        height=h,
                        scale=args.scale,
                        safe_margin_pct=args.safe_margin_pct,
                        brand_tokens=brand_tokens,
                        query_string=qs,
                        export_formats=run_formats,
                        force_export=force_export,
                        out_dir=out_dir,
                        file_prefix=run_prefix,
                        ratio_tag=run_ratio,
                        full_page=args.full_page,
                        timeout_ms=args.timeout_ms,
                        auto_fix=args.auto_fix,
                        max_fix_rounds=args.max_fix_rounds,
                        fixed_html_out=args.fixed_html_out.expanduser().resolve() if args.fixed_html_out else None,
                    )
                    runs.append(report)

                # If --all-slides + pdf requested, export combined multi-page vector PDF once
                if args.all_slides and len(slide_ids) > 1 and "pdf" in explicit_formats:
                    all_passed = all(r["status"] == "PASS" for r in runs)
                    if force_export or all_passed:
                        pdf_rep = audit_and_render_single(
                            browser=browser,
                            input_path=input_path,
                            width=w,
                            height=h,
                            scale=args.scale,
                            safe_margin_pct=args.safe_margin_pct,
                            brand_tokens=brand_tokens,
                            query_string=args.query_string,
                            export_formats=["pdf"],
                            force_export=True,
                            out_dir=out_dir,
                            file_prefix=prefix,
                            ratio_tag=f"{ratio_tag}_deck_pdf",
                            full_page=False,
                            timeout_ms=args.timeout_ms,
                        )
                        runs.append(pdf_rep)
                # If pptx requested, export natively editable PowerPoint deck via M11 export_pptx
                if "pptx" in explicit_formats:
                    all_passed = all(r["status"] == "PASS" for r in runs)
                    if force_export or all_passed:
                        from export_pptx import export_html_to_pptx

                        pptx_path = out_dir / f"{prefix}_{ratio_tag.replace(':', 'x')}_{w}x{h}.pptx"
                        pptx_res = export_html_to_pptx(
                            input_path=input_path,
                            output_path=pptx_path,
                            width=w,
                            height=h,
                            brand=args.brand,
                            query_string=args.query_string,
                            all_slides=args.all_slides or (len(slide_ids) > 1),
                            timeout_ms=args.timeout_ms,
                            browser=browser,
                        )
                        runs[-1].setdefault("exports", []).append(
                            {
                                "format": "pptx",
                                "ratio": ratio_tag,
                                "logical_size": f"{w}x{h}",
                                "editable_textboxes": pptx_res["total_editable_textboxes"],
                                "slides_exported": pptx_res["slides_exported"],
                                "path": pptx_res["pptx_path"],
                            }
                        )
        finally:
            browser.close()

    overall_errors = sum(r["summary"]["error_count"] for r in runs)
    overall_warnings = sum(r["summary"]["warning_count"] for r in runs)
    final_output: Dict[str, Any] = {
        "input": str(input_path),
        "brand_override": args.brand,
        "overall_status": "PASS" if overall_errors == 0 else "FAIL",
        "total_errors": overall_errors,
        "total_warnings": overall_warnings,
        "runs": runs,
    }

    if args.report_out:
        args.report_out.parent.mkdir(parents=True, exist_ok=True)
        args.report_out.write_text(json.dumps(final_output, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(final_output, ensure_ascii=False, indent=2))
    if args.strict and (overall_errors > 0 or (args.fail_on_warn and overall_warnings > 0)):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
