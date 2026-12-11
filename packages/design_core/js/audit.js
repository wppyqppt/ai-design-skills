({ safeMarginPct, viewportW, viewportH, networkStatusMap, layoutMode = 'poster', fullPage = false }) => {
  const resolvedLayoutMode = String(layoutMode || 'poster').toLowerCase() === 'web' ? 'web' : 'poster';
  const isWebMode = resolvedLayoutMode === 'web';
  const isFullPageWeb = Boolean(fullPage && isWebMode);
  const scrollX = window.scrollX || window.pageXOffset || 0;
  const scrollY = window.scrollY || window.pageYOffset || 0;
  const docW = Math.max(
    viewportW,
    document.documentElement ? document.documentElement.scrollWidth : 0,
    document.body ? document.body.scrollWidth : 0
  );
  const docH = Math.max(
    viewportH,
    document.documentElement ? document.documentElement.scrollHeight : 0,
    document.body ? document.body.scrollHeight : 0
  );
  const auditW = isFullPageWeb ? docW : viewportW;
  const auditH = isFullPageWeb ? docH : viewportH;
  const toAuditRect = (r, isPinnedFixed = false) => {
    if (!isFullPageWeb || isPinnedFixed) {
      return { left: r.left, top: r.top, right: r.right, bottom: r.bottom, width: r.width, height: r.height };
    }
    return {
      left: r.left + scrollX,
      top: r.top + scrollY,
      right: r.right + scrollX,
      bottom: r.bottom + scrollY,
      width: r.width,
      height: r.height,
    };
  };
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

  const getEffectiveVisibility = (el) => {
    if (!el || el.nodeType !== 1) return { visible: false, effectiveOpacity: 0 };
    let effectiveOpacity = 1.0;
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const style = window.getComputedStyle(cur);
      if (style.display === 'none' || style.visibility === 'hidden' || style.visibility === 'collapse') {
        return { visible: false, effectiveOpacity: 0 };
      }
      const op = parseFloat(style.opacity);
      if (!Number.isNaN(op)) {
        effectiveOpacity *= Math.max(0, Math.min(1, op));
        if (effectiveOpacity < 0.05) {
          return { visible: false, effectiveOpacity };
        }
      }
      cur = cur.parentElement || (cur.parentNode && cur.parentNode.nodeType === 1 ? cur.parentNode : null);
    }
    const rect = el.getBoundingClientRect();
    return {
      visible: rect.width > 0.5 && rect.height > 0.5,
      effectiveOpacity,
    };
  };

  const isVisible = (el) => getEffectiveVisibility(el).visible;

  // --- Color parsing & WCAG contrast math ---
  const parseRgba = (str) => {
    if (!str || str === 'transparent') return [0, 0, 0, 0];
    const m = str.match(/rgba?\(\s*([\d.]+)\s*[,\s]\s*([\d.]+)\s*[,\s]\s*([\d.]+)(?:\s*[,/]\s*([\d.]+)(%)?)?\s*\)/);
    if (!m) return null;
    let alpha = 1.0;
    if (m[4] !== undefined) {
      alpha = parseFloat(m[4]);
      if (m[5] === '%') alpha = alpha / 100.0;
    }
    return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), alpha];
  };

  const isSvgTextNode = (el) => {
    if (!el || el.nodeType !== 1) return false;
    if (typeof SVGTextContentElement !== 'undefined' && el instanceof SVGTextContentElement) return true;
    return el.namespaceURI === 'http://www.w3.org/2000/svg';
  };

  const resolveTextForeground = (el, cs, isSvgNode) => {
    if (isSvgNode) {
      const attrFill = (el.getAttribute('fill') || '').trim().toLowerCase();
      const rawFill = (cs.fill || '').trim();
      const lowerFill = rawFill.toLowerCase();
      if (lowerFill === 'none') {
        const rawStroke = (cs.stroke || '').trim();
        if (rawStroke && rawStroke.toLowerCase() !== 'none') {
          const strokeRgba = parseRgba(rawStroke);
          if (strokeRgba) return { rgba: strokeRgba, raw: rawStroke };
        }
        return { rgba: null, raw: rawFill };
      }
      if (!rawFill || lowerFill === 'currentcolor' || (attrFill === 'currentcolor' && !parseRgba(rawFill))) {
        return { rgba: parseRgba(cs.color), raw: cs.color };
      }
      const fillRgba = parseRgba(rawFill);
      if (fillRgba) {
        const fillOp = parseFloat(cs.fillOpacity);
        if (!Number.isNaN(fillOp) && fillOp >= 0 && fillOp < 1) {
          fillRgba[3] = Math.max(0, Math.min(1, fillRgba[3] * fillOp));
        }
        return { rgba: fillRgba, raw: rawFill };
      }
      return { rgba: null, raw: rawFill };
    }
    return { rgba: parseRgba(cs.color), raw: cs.color };
  };

  const isRisoOverprintEl = (el) => {
    const host = el.closest('[data-riso-overprint]');
    if (!host) return false;
    const val = (host.getAttribute('data-riso-overprint') || '').trim().toLowerCase();
    return val !== 'false' && val !== '0' && val !== 'off';
  };

  const getAuditRole = (el) => {
    const host = el.closest('[data-audit-role]');
    if (!host) return '';
    return (host.getAttribute('data-audit-role') || '').trim().toLowerCase();
  };

  const getPinnedLayerInfo = (el) => {
    let cur = el;
    while (cur && cur.nodeType === 1 && cur !== document.documentElement) {
      const pos = (window.getComputedStyle(cur).position || '').toLowerCase();
      if (pos === 'fixed' || pos === 'sticky') {
        return { isPinned: true, position: pos, layerRoot: cur };
      }
      cur = cur.parentElement || (cur.parentNode && cur.parentNode.nodeType === 1 ? cur.parentNode : null);
    }
    return { isPinned: false, position: 'static', layerRoot: null };
  };

  const computeClippedVisibleRect = (el, rawRect, elStyle, pinnedInfo = null) => {
    const isFixedLayer = Boolean((elStyle && elStyle.position === 'fixed') || (pinnedInfo && pinnedInfo.position === 'fixed'));
    const base = toAuditRect(rawRect, isFixedLayer);
    let left = base.left;
    let top = base.top;
    let right = base.right;
    let bottom = base.bottom;
    let clippedByAncestor = false;
    const isFixed = elStyle && elStyle.position === 'fixed';

    let cur = el.parentElement;
    while (cur && cur.nodeType === 1 && cur !== document.documentElement) {
      const pcs = window.getComputedStyle(cur);
      if (isFixed) {
        const createsContainingBlock =
          (pcs.transform && pcs.transform !== 'none') ||
          (pcs.filter && pcs.filter !== 'none') ||
          (pcs.perspective && pcs.perspective !== 'none') ||
          (pcs.willChange && /\b(transform|filter|perspective)\b/.test(pcs.willChange));
        if (!createsContainingBlock) {
          cur = cur.parentElement;
          continue;
        }
      }
      const ox = (pcs.overflowX || pcs.overflow || '').toLowerCase();
      const oy = (pcs.overflowY || pcs.overflow || '').toLowerCase();
      const clipsX = ox === 'hidden' || ox === 'clip';
      const clipsY = oy === 'hidden' || oy === 'clip';
      if (clipsX || clipsY) {
        const curPinnedFixed = (pcs.position || '').toLowerCase() === 'fixed';
        const cr = toAuditRect(cur.getBoundingClientRect(), curPinnedFixed);
        if (clipsX) {
          const nextL = Math.max(left, cr.left);
          const nextR = Math.min(right, cr.right);
          if (nextL > left + 0.5 || nextR < right - 0.5) clippedByAncestor = true;
          left = nextL;
          right = nextR;
        }
        if (clipsY) {
          const nextT = Math.max(top, cr.top);
          const nextB = Math.min(bottom, cr.bottom);
          if (nextT > top + 0.5 || nextB < bottom - 0.5) clippedByAncestor = true;
          top = nextT;
          bottom = nextB;
        }
      }
      cur = cur.parentElement;
    }

    const width = Math.max(0, right - left);
    const height = Math.max(0, bottom - top);
    const isFullyClipped = width <= 0.5 || height <= 0.5 || right <= 0 || left >= auditW || bottom <= 0 || top >= auditH;
    return {
      rect: { left, top, right, bottom, width, height },
      clippedByAncestor,
      isFullyClipped,
    };
  };

  const checkSvgTextHorizontalOverflow = (el, rect) => {
    const ownerSvg = el.ownerSVGElement || (el.closest ? el.closest('svg') : null);
    if (!ownerSvg) return null;

    const vbAttr = (ownerSvg.getAttribute('viewBox') || '').trim();
    const vbNums = vbAttr ? vbAttr.split(/[\s,]+/).map(Number).filter((n) => !Number.isNaN(n)) : [];
    if (vbNums.length === 4 && typeof el.getBBox === 'function') {
      try {
        const bbox = el.getBBox();
        if (bbox && bbox.width > 0) {
          let minX = bbox.x;
          let maxX = bbox.x + bbox.width;
          const svgCtm = typeof ownerSvg.getScreenCTM === 'function' ? ownerSvg.getScreenCTM() : null;
          const elCtm = typeof el.getScreenCTM === 'function' ? el.getScreenCTM() : null;
          if (svgCtm && elCtm) {
            try {
              const rel = svgCtm.inverse().multiply(elCtm);
              const corners = [
                [bbox.x, bbox.y],
                [bbox.x + bbox.width, bbox.y],
                [bbox.x, bbox.y + bbox.height],
                [bbox.x + bbox.width, bbox.y + bbox.height],
              ];
              const xs = corners.map(([px, py]) => rel.a * px + rel.c * py + rel.e);
              minX = Math.min(...xs);
              maxX = Math.max(...xs);
            } catch (_) {}
          }
          const vbMinX = vbNums[0];
          const vbMaxX = vbNums[0] + vbNums[2];
          const tol = Math.max(2, vbNums[2] * 0.002);
          if (minX < vbMinX - tol || maxX > vbMaxX + tol) {
            return {
              basis: 'svg-viewBox',
              minX: Number(minX.toFixed(1)),
              maxX: Number(maxX.toFixed(1)),
              viewBoxMinX: vbMinX,
              viewBoxMaxX: vbMaxX,
            };
          }
          return null;
        }
      } catch (_) {}
    }

    const svgRect = ownerSvg.getBoundingClientRect();
    if (svgRect.width > 0 && (rect.left < svgRect.left - 2 || rect.right > svgRect.right + 2)) {
      return {
        basis: 'svg-rect',
        left: Number(rect.left.toFixed(1)),
        right: Number(rect.right.toFixed(1)),
        svgLeft: Number(svgRect.left.toFixed(1)),
        svgRight: Number(svgRect.right.toFixed(1)),
      };
    }
    return null;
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
      const imgPinned = getPinnedLayerInfo(img);
      const imgAuditRect = toAuditRect(rect, imgPinned.position === 'fixed');
      if (!isFullBleed && imgAuditRect.top < auditH && imgAuditRect.bottom > 0 && imgAuditRect.width >= 40 && imgAuditRect.height >= 40) {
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
          rect: { left: imgAuditRect.left, top: imgAuditRect.top, right: imgAuditRect.right, bottom: imgAuditRect.bottom },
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
    const visInfo = getEffectiveVisibility(el);
    if (!visInfo.visible || visInfo.effectiveOpacity < 0.05) continue;
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'SVG', 'PATH', 'META', 'LINK', 'TITLE', 'DESC', 'DEFS'].includes((el.tagName || '').toUpperCase())) continue;
    if (el.closest('[aria-hidden="true"]')) continue;

    // Check whether element owns direct non-empty text
    const directText = Array.from(el.childNodes)
      .filter((n) => n.nodeType === 3)
      .map((n) => n.textContent.trim())
      .join(' ')
      .trim();
    if (!directText) continue;

    const rect = el.getBoundingClientRect();
    const pinnedInfo = getPinnedLayerInfo(el);
    // In single-viewport mode, skip elements below the fold; in --full-page --layout-mode web, audit the entire document!
    if (!isFullPageWeb && (rect.top >= viewportH + 4 || rect.bottom <= -4)) continue;

    const cs = window.getComputedStyle(el);
    // Measure tight text range bounds and intersect with any overflow:hidden|clip ancestor masks
    const range = document.createRange();
    range.selectNodeContents(el);
    const tRect = range.getBoundingClientRect();
    const rawBox = (tRect.width > 0 && tRect.height > 0) ? tRect : rect;
    const clipInfo = computeClippedVisibleRect(el, rawBox, cs, pinnedInfo);
    // Completely clipped outside overflow:hidden|clip marquee/reveal masks -> skip all geometric & contrast checks
    if (clipInfo.isFullyClipped) continue;
    const box = clipInfo.rect;

    checkedTextElements++;
    const sel = getSelector(el);
    const uid = ensureUid(el);
    const isSvgNode = isSvgTextNode(el);
    const isInSvgSubtree = isSvgNode || Boolean(el.closest && el.closest('svg'));
    const risoOverprint = isRisoOverprintEl(el);
    const auditRole = getAuditRole(el);
    const isStampRole = auditRole === 'stamp';
    const isBadgeRole = auditRole === 'badge';
    const isMetaRole = auditRole === 'meta';
    const isFrameTickRole = auditRole === 'frame-tick' || auditRole === 'crop-mark';
    const isPlayerControlsRole = auditRole === 'player-controls';
    const isMicroRole = isStampRole || isBadgeRole || isMetaRole || isFrameTickRole || isPlayerControlsRole;

    // 3a. Horizontal overflow check
    const isBlockLike = cs.display !== 'inline';
    if (isSvgNode || (isInSvgSubtree && typeof el.getBBox === 'function')) {
      const svgOvf = checkSvgTextHorizontalOverflow(el, rect);
      if (svgOvf) {
        errors.push({
          code: 'TEXT_HORIZONTAL_OVERFLOW',
          category: 'layout',
          selector: sel,
          _uid: uid,
          message:
            svgOvf.basis === 'svg-viewBox'
              ? `SVG text exceeds owner <svg> viewBox horizontal bounds ([${svgOvf.minX}, ${svgOvf.maxX}] outside [${svgOvf.viewBoxMinX}, ${svgOvf.viewBoxMaxX}]).`
              : `SVG text exceeds owner <svg> rendered bounds ([${svgOvf.left}, ${svgOvf.right}] outside [${svgOvf.svgLeft}, ${svgOvf.svgRight}]).`,
          details: { text: directText.slice(0, 60), ...svgOvf },
        });
      }
    } else if (isBlockLike && el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 2) {
      errors.push({
        code: 'TEXT_HORIZONTAL_OVERFLOW',
        category: 'layout',
        selector: sel,
        _uid: uid,
        message: `Text overflows container width (scrollWidth=${el.scrollWidth}px > clientWidth=${el.clientWidth}px).`,
        details: { text: directText.slice(0, 60), scrollWidth: el.scrollWidth, clientWidth: el.clientWidth },
      });
    }

    // 3b. Vertical clipped overflow check (HTML box overflow only; not applicable to SVG text elements)
    const clipsY = ['hidden', 'clip', 'auto', 'scroll'].includes(cs.overflowY);
    if (!isSvgNode && isBlockLike && clipsY && el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 3) {
      errors.push({
        code: 'TEXT_VERTICAL_OVERFLOW',
        category: 'layout',
        selector: sel,
        _uid: uid,
        message: `Text clipped vertically (scrollHeight=${el.scrollHeight}px > clientHeight=${el.clientHeight}px).`,
        details: { text: directText.slice(0, 60), scrollHeight: el.scrollHeight, clientHeight: el.clientHeight },
      });
    }

    // 3c. Canvas safe-margin check (6% of short edge) — disabled in scrollable web mode,
    // for CAD frame ticks / crop marks, and for interactive player-controls bars.
    // Uses clipped visible intersection `box` so marquee / masked text is audited strictly by visible bounds.
    if (!isWebMode && !isFrameTickRole && !isPlayerControlsRole) {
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
    }

    textBoxes.push({
      el,
      sel,
      uid,
      text: directText.slice(0, 50),
      rect: box,
      risoOverprint,
      isStamp: isStampRole,
      isPinned: pinnedInfo.isPinned,
      pinnedPosition: pinnedInfo.position,
      layerRoot: pinnedInfo.layerRoot,
    });

    // 3d. WCAG Contrast estimation (AP-02 is a blocking error)
    const primaryFont = (cs.fontFamily || '').split(',')[0].replace(/['"]/g, '').trim();
    if (primaryFont) usedFontFamilies.add(primaryFont);

    const { rgba: fg, raw: fgRaw } = resolveTextForeground(el, cs, isSvgNode);
    if (fg) {
      const fontSize = parseFloat(cs.fontSize) || 16;
      const fontWeight = parseInt(cs.fontWeight, 10) || 400;
      const isLargeText = fontSize >= 24 || (fontSize >= 18.66 && fontWeight >= 700);
      const minRatio = isLargeText ? 3.0 : 4.5;

      let alreadyFlaggedContrast = false;
      let bg = null;
      let hasScrimOrGlass = false;
      let compositedFg = fg;

      // For SVG text nodes, skip DOM contrast against outer HTML container backgrounds
      // and defer strictly to actual rendered pixel sampling in pixel.py.
      if (!isSvgNode) {
        const resolvedBg = resolveEffectiveBackground(el, rawBox);
        bg = resolvedBg.rgba;
        hasScrimOrGlass = resolvedBg.hasScrimOrGlass;
        compositedFg = compositeOver(fg, bg);

        if (!risoOverprint && !isStampRole) {
          const ratio = contrastRatio(compositedFg, bg);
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
                fg_color: fgRaw,
                est_bg_rgb: bg.slice(0, 3).map((v) => Math.round(v)),
              },
            });
          }
        }
      }

      const sampleFg = isSvgNode ? fg : compositedFg;
      pixelTextSamples.push({
        selector: sel,
        _uid: uid,
        text: directText.slice(0, 50),
        rect: { left: box.left, top: box.top, right: box.right, bottom: box.bottom },
        fg_rgb: [Math.round(sampleFg[0]), Math.round(sampleFg[1]), Math.round(sampleFg[2])],
        fg_alpha: isSvgNode ? Number(Math.max(0, Math.min(1, fg[3])).toFixed(3)) : 1.0,
        effective_opacity: Number(visInfo.effectiveOpacity.toFixed(3)),
        font_size: Number(fontSize.toFixed(1)),
        is_svg: isSvgNode,
        riso_overprint: risoOverprint,
        audit_role: auditRole || null,
        is_large_text: isLargeText,
        min_ratio: minRatio,
        already_warned: alreadyFlaggedContrast,
      });

      if (!isSvgNode && !risoOverprint && !isStampRole && !hasScrimOrGlass && imgs.length > 0) {
        // Check if text sits over a visible raster image without scrim/glass protection
        const overlapsImg = imgs.some((im) => {
          if (!isVisible(im)) return false;
          const ir = toAuditRect(im.getBoundingClientRect(), getPinnedLayerInfo(im).position === 'fixed');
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
      if (!isSvgNode && !risoOverprint && !isStampRole && bg) {
        const [, bgSat, bgLight] = rgbToHsl(bg);
        const [, fgSat, fgLight] = rgbToHsl(compositedFg);
        if (bgSat >= 0.30 && bgLight >= 0.18 && bgLight <= 0.82 && fgSat < 0.08 && fgLight >= 0.25 && fgLight <= 0.78) {
          warnings.push({
            code: 'GREY_ON_COLORED_BG',
            category: 'refactoring-ui',
            selector: sel,
            message: 'Neutral grey text detected on a colored background (Refactoring UI §2.3 / AP-13). Use a background-hue-tinted color instead.',
            details: { text: directText.slice(0, 50), fg_color: fgRaw, est_bg_rgb: bg.slice(0, 3).map((v) => Math.round(v)) },
          });
        }
      }

      // 3e-2. Refactoring UI §2.2 & §4.5 (AP-17): Proportional line-height & minimum UI font weight
      if (!isSvgNode && !isStampRole) {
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
          const isRealBodyParagraph = directText.length >= 20 && !isMicroRole;
          if (fontSize <= 18 && isMultiline && lhRatio < 1.35 && isRealBodyParagraph) {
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
      }

      // 3e-3. Refactoring UI §4.3 (AP-04): Line measure check on multi-line paragraphs
      if (!isSvgNode && !isMicroRole && el.tagName === 'P' && directText.length >= 40 && fontSize <= 22) {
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
  const isBrandOrMulticolorSvg = (svg) => {
    const checkAttrOn = (node, attr) => {
      if (!node || !node.hasAttribute || !node.hasAttribute(attr)) return false;
      const v = (node.getAttribute(attr) || '').trim().toLowerCase();
      return v !== 'false' && v !== '0' && v !== 'off';
    };
    if (checkAttrOn(svg, 'data-brand-mark') || checkAttrOn(svg, 'data-multicolor')) return true;
    const host = svg.closest ? svg.closest('[data-brand-mark], [data-multicolor]') : null;
    if (host && (checkAttrOn(host, 'data-brand-mark') || checkAttrOn(host, 'data-multicolor'))) return true;
    const sr = (svg.getAttribute('shape-rendering') || '').trim().toLowerCase();
    if (sr === 'crispedges') return true;
    if (svg.querySelector && svg.querySelector('[shape-rendering="crispEdges"], [shape-rendering="crispedges"]')) return true;
    return false;
  };

  const svgs = Array.from(document.querySelectorAll('svg'));
  let checkedSvgs = 0;
  for (const svg of svgs) {
    if (!isVisible(svg)) continue;
    const rect = svg.getBoundingClientRect();
    if (!isFullPageWeb && (rect.top >= viewportH + 4 || rect.bottom <= -4)) continue;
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
      // Exempt brand marks (`data-brand-mark`), multicolor icons (`data-multicolor`), and pixel-art icons (`shape-rendering="crispEdges"`).
      if (intrinsicMax > 0 && intrinsicMax <= 32 && !isBrandOrMulticolorSvg(svg)) {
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

  // AP-18: Single Primary CTA discipline per viewport frame (exempt in component sandboxes / living design systems).
  // In `--layout-mode web`, partition global <header>/<nav> CTA separately from <main> first-screen Hero CTA
  // so standard multi-section websites (1 header booking CTA + 1 Hero CTA) do not false-positive.
  const primaryCtas = Array.from(document.querySelectorAll('[data-slot="cta"], .btn-primary, .cta-btn, .cta-pill')).filter((el) => {
    if (!isVisible(el)) return false;
    if (el.closest('[data-audit-role="component-sandbox"], [data-audit-exempt*="AP-18"]')) return false;
    const r = el.getBoundingClientRect();
    return r.top < viewportH + 4 && r.bottom > -4;
  });
  if (isWebMode) {
    const headerNavCtas = primaryCtas.filter((el) => Boolean(el.closest('header, nav')));
    const mainHeroCtas = primaryCtas.filter((el) => !el.closest('header, nav'));
    if (headerNavCtas.length > 1) {
      warnings.push({
        code: 'MULTIPLE_PRIMARY_CTAS',
        category: 'refactoring-ui',
        selector: headerNavCtas.map(getSelector).join(', '),
        message: `Found ${headerNavCtas.length} primary CTA elements inside <header>/<nav> (AP-18 allows at most 1 global nav Primary CTA).`,
        details: { count: headerNavCtas.length, zone: 'header-nav' },
      });
    }
    if (mainHeroCtas.length > 1) {
      warnings.push({
        code: 'MULTIPLE_PRIMARY_CTAS',
        category: 'refactoring-ui',
        selector: mainHeroCtas.map(getSelector).join(', '),
        message: `Found ${mainHeroCtas.length} primary CTA elements in first-screen <main> hero (AP-18 allows at most 1 Hero Primary CTA).`,
        details: { count: mainHeroCtas.length, zone: 'main-hero' },
      });
    }
  } else if (primaryCtas.length > 1) {
    warnings.push({
      code: 'MULTIPLE_PRIMARY_CTAS',
      category: 'refactoring-ui',
      selector: primaryCtas.map(getSelector).join(', '),
      message: `Found ${primaryCtas.length} primary CTA elements in one frame (AP-18 allows at most 1 Primary CTA).`,
      details: { count: primaryCtas.length },
    });
  }

  // Multi-slide detection hint (unified across slide-deck, social carousel, and generic [data-slide])
  const slidePages = Array.from(document.querySelectorAll('.slide-page[data-slide], .carousel-slide[data-slide], [data-slide]'));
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
      if (a.risoOverprint || b.risoOverprint || a.isStamp || b.isStamp) continue;
      // Skip cross-layer overlap between position:fixed/sticky overlays (sticky navbars,
      // bottom taskbars/docks, drawers) and normal document-flow elements (or distinct pinned layers).
      if (a.isPinned !== b.isPinned) continue;
      if (a.isPinned && b.isPinned && a.layerRoot !== b.layerRoot) continue;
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
      audit_width: auditW,
      audit_height: auditH,
      document_width: docW,
      document_height: docH,
      full_page: isFullPageWeb,
      layout_mode: resolvedLayoutMode,
      safe_margin_pct: safeMarginPct,
      safe_margin_px: Number(safeMarginPx.toFixed(1)),
      safe_margin_enforced: !isWebMode,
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
