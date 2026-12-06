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
