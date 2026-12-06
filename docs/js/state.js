/* ============================================================================
   Asset-Driven Designer Web Studio v2.0 — Core State, History & Color Math
   ============================================================================ */

export const state = {
  isLocalStudio: false,
  serverVersion: '2.0.0',
  browserPoolStats: null,
  template: 'poster_hero_composite.html',
  templatesRegistry: [],
  activeTemplateMeta: null,
  templateSearch: '',
  templateFilterCat: 'all',
  brand: 'default_tech',
  customBrandTokens: null,
  slideIndex: '1',
  width: 1920,
  height: 1080,
  ratioLabel: '16:9',
  zoomMode: 'fit', // 'fit' | number (e.g. 0.5, 0.75, 1.0)
  currentScale: 0.5,
  showSafeGuides: false,
  inlineEditEnabled: true,
  zoneClass: 'zone-left-column',
  scrimClass: 'scrim-left',
  accentOverride: null,
  selectedHeroUri: null,
  brandsCache: {},
  assetsCatalog: [],
  motionPlaying: false,
  motionTime: 1.6,
  motionDuration: 9.0,
  motionRafId: null,
  motionLastTs: null,
  activeTimelineSpec: null,
  tokenViewerBrand: 'default_tech',
  lastAuditReport: null,
  isBusy: false,
  // Undo / Redo HTML snapshot stacks (per-template)
  undoStack: [],
  redoStack: [],
};

export const $ = (sel) => document.querySelector(sel);
export const $$ = (sel) => Array.from(document.querySelectorAll(sel));

export function showToast(msg) {
  const el = $('#toast');
  if (!el) return;
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => el.classList.remove('show'), 2800);
}

export function setBusy(busy, label = '') {
  state.isBusy = busy;
  ['#runAuditBtn', '#autoFixBtn', '#exportPrimaryBtn', '#exportSecondaryBtn', '#exportPptxBtn'].forEach((sel) => {
    const btn = $(sel);
    if (btn) btn.disabled = busy;
  });
  if (busy && label) showToast(label);
}

export function updateHistoryButtons() {
  const uBtn = $('#undoBtn');
  const rBtn = $('#redoBtn');
  if (uBtn) uBtn.disabled = state.undoStack.length === 0;
  if (rBtn) rBtn.disabled = state.redoStack.length === 0;
}

export function pushSnapshot(html) {
  if (!html) return;
  const top = state.undoStack[state.undoStack.length - 1];
  if (top === html) return;
  state.undoStack.push(html);
  if (state.undoStack.length > 25) state.undoStack.shift();
  state.redoStack = [];
  updateHistoryButtons();
}

export function clearHistory() {
  state.undoStack = [];
  state.redoStack = [];
  updateHistoryButtons();
}

/* ---------- Color & CIE Lab Math ---------- */
export function hexToRgb(hex) {
  const clean = (hex || '').replace('#', '').trim();
  const full = clean.length === 3 ? clean.split('').map((c) => c + c).join('') : clean;
  if (full.length !== 6) return [128, 128, 128];
  return [parseInt(full.slice(0, 2), 16), parseInt(full.slice(2, 4), 16), parseInt(full.slice(4, 6), 16)];
}

export function rgbToHex([r, g, b]) {
  const clamp = (v) => Math.max(0, Math.min(255, Math.round(v)));
  return '#' + [clamp(r), clamp(g), clamp(b)].map((v) => v.toString(16).padStart(2, '0')).join('').toUpperCase();
}

export function rgbToHsl([r, g, b]) {
  const rn = r / 255, gn = g / 255, bn = b / 255;
  const mx = Math.max(rn, gn, bn), mn = Math.min(rn, gn, bn);
  const l = (mx + mn) / 2;
  const d = mx - mn;
  if (d === 0) return [0, 0, l];
  const s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
  let h = 0;
  if (mx === rn) h = ((gn - bn) / d + (gn < bn ? 6 : 0)) / 6;
  else if (mx === gn) h = ((bn - rn) / d + 2) / 6;
  else h = ((rn - gn) / d + 4) / 6;
  return [h * 360, s, l];
}

export function hslToRgb(h, s, l) {
  const hn = (((h % 360) + 360) % 360) / 360;
  const sn = Math.max(0, Math.min(1, s));
  const ln = Math.max(0, Math.min(1, l));
  if (sn === 0) {
    const v = Math.round(ln * 255);
    return [v, v, v];
  }
  const q = ln < 0.5 ? ln * (1 + sn) : ln + sn - ln * sn;
  const p = 2 * ln - q;
  const hue2rgb = (t) => {
    let tt = t;
    if (tt < 0) tt += 1;
    if (tt > 1) tt -= 1;
    if (tt < 1 / 6) return p + (q - p) * 6 * tt;
    if (tt < 1 / 2) return q;
    if (tt < 2 / 3) return p + (q - p) * (2 / 3 - tt) * 6;
    return p;
  };
  return [Math.round(hue2rgb(hn + 1 / 3) * 255), Math.round(hue2rgb(hn) * 255), Math.round(hue2rgb(hn - 1 / 3) * 255)];
}

export function rgbToLab([r, g, b]) {
  const lin = (c) => {
    const v = c / 255;
    return v > 0.04045 ? Math.pow((v + 0.055) / 1.055, 2.4) : v / 12.92;
  };
  const R = lin(r), G = lin(g), B = lin(b);
  const x = (R * 0.4124564 + G * 0.3575761 + B * 0.1804375) / 0.95047;
  const y = R * 0.2126729 + G * 0.7151522 + B * 0.0721750;
  const z = (R * 0.0193339 + G * 0.1191920 + B * 0.9503041) / 1.08883;
  const f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const fx = f(x), fy = f(y), fz = f(z);
  return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)];
}

export function deltaELab(hexA, hexB) {
  const [l1, a1, b1] = rgbToLab(hexToRgb(hexA));
  const [l2, a2, b2] = rgbToLab(hexToRgb(hexB));
  return Math.hypot(l1 - l2, a1 - a2, b1 - b2);
}

export async function getBrandTokens(brandId) {
  if (brandId === '__custom__' && state.customBrandTokens) {
    return state.customBrandTokens;
  }
  if (state.brandsCache[brandId]) return state.brandsCache[brandId];
  const resp = await fetch(`./brands/${brandId}.json`);
  const json = await resp.json();
  state.brandsCache[brandId] = json;
  return json;
}

export async function detectBackend() {
  try {
    const resp = await fetch('/api/health', { cache: 'no-store' });
    if (resp.ok) {
      const data = await resp.json();
      if (data && data.mode === 'studio') {
        state.isLocalStudio = true;
        state.serverVersion = data.version || '2.0.0';
        state.browserPoolStats = data.browser_pool || null;
        const pill = $('#modePill');
        pill.classList.add('is-local');
        const poolTxt = data.browser_pool
          ? `BrowserPool: launches=${data.browser_pool.launches}, reused=${data.browser_pool.reused_calls}`
          : 'Playwright + FFmpeg ready';
        pill.title = `Local Studio v${state.serverVersion} · ${poolTxt}`;
        $('#modeLabel').textContent = `LOCAL STUDIO v${state.serverVersion} · ${data.db_assets ?? 0} ASSETS`;
        return;
      }
    }
  } catch (_) {}
  state.isLocalStudio = false;
  $('#modePill').classList.remove('is-local');
  $('#modeLabel').textContent = 'PLAYGROUND · STATIC';
}
