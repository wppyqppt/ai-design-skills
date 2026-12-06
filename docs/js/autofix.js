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
