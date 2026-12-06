/* ============================================================================
   Asset-Driven Designer — Dual-Mode Visual Studio Controller
   - Static Playground Mode (GitHub Pages): client-side CIE Lab search, live
     iframe editing, live brand token injection, SRT beat parser, and in-iframe
     DOM + Refactoring UI audit.
   - Local Studio Mode (python3 web_studio/server.py): auto-detected via
     GET /api/health, unlocking SQLite asset query, drag/drop upload + ingest,
     Playwright audit, and @2x PNG / Vector PDF / FFmpeg MP4 downloads.
   ============================================================================ */

const state = {
  isLocalStudio: false,
  template: 'poster_hero_composite.html',
  brand: 'default_tech',
  slideIndex: '1',
  width: 1920,
  height: 1080,
  ratioLabel: '16:9',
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
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

function showToast(msg) {
  const el = $('#toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => el.classList.remove('show'), 2600);
}

/* ---------- CIE Lab Perceptual Color Math (for Static Mode Asset Ranking) ---------- */
function hexToRgb(hex) {
  const clean = (hex || '').replace('#', '').trim();
  const full = clean.length === 3 ? clean.split('').map((c) => c + c).join('') : clean;
  if (full.length !== 6) return [128, 128, 128];
  return [parseInt(full.slice(0, 2), 16), parseInt(full.slice(2, 4), 16), parseInt(full.slice(4, 6), 16)];
}

function rgbToLab([r, g, b]) {
  const lin = (c) => {
    const v = c / 255;
    return v > 0.04045 ? Math.pow((v + 0.055) / 1.055, 2.4) : v / 12.92;
  };
  const R = lin(r), G = lin(g), B = lin(b);
  const x = (R * 0.4124564 + G * 0.3575761 + B * 0.1804375) / 0.95047;
  const y = (R * 0.2126729 + G * 0.7151522 + B * 0.0721750);
  const z = (R * 0.0193339 + G * 0.1191920 + B * 0.9503041) / 1.08883;
  const f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const fx = f(x), fy = f(y), fz = f(z);
  return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)];
}

function deltaELab(hexA, hexB) {
  const [l1, a1, b1] = rgbToLab(hexToRgb(hexA));
  const [l2, a2, b2] = rgbToLab(hexToRgb(hexB));
  return Math.hypot(l1 - l2, a1 - a2, b1 - b2);
}

/* ---------- Detect Local Studio Backend ---------- */
async function detectBackend() {
  try {
    const resp = await fetch('/api/health', { cache: 'no-store' });
    if (resp.ok) {
      const data = await resp.json();
      if (data && data.mode === 'studio') {
        state.isLocalStudio = true;
        $('#modePill').classList.add('is-local');
        $('#modeLabel').textContent = `LOCAL STUDIO · LIVE (${data.db_assets ?? 0} ASSETS)`;
        return;
      }
    }
  } catch (_) {
    // Running on static GitHub Pages or static server
  }
  state.isLocalStudio = false;
  $('#modePill').classList.remove('is-local');
  $('#modeLabel').textContent = 'PLAYGROUND · STATIC';
}

/* ---------- Load Brand Tokens ---------- */
async function getBrandTokens(brandId) {
  if (state.brandsCache[brandId]) return state.brandsCache[brandId];
  const resp = await fetch(`./brands/${brandId}.json`);
  const json = await resp.json();
  state.brandsCache[brandId] = json;
  return json;
}

/* ---------- Stage Responsive Scaling ---------- */
function fitStageToContainer() {
  const wrap = $('#stageWrap');
  const shell = $('#stageShell');
  const iframe = $('#previewFrame');
  if (!wrap || !shell || !iframe) return;

  const availW = Math.max(240, wrap.clientWidth - 48);
  const availH = Math.max(180, wrap.clientHeight - 48);
  const scale = Math.min(availW / state.width, availH / state.height, 1);

  shell.style.width = `${Math.round(state.width * scale)}px`;
  shell.style.height = `${Math.round(state.height * scale)}px`;
  iframe.style.width = `${state.width}px`;
  iframe.style.height = `${state.height}px`;
  iframe.style.transform = `scale(${scale.toFixed(4)})`;

  $('#stageResLabel').textContent = `${state.width} × ${state.height} (${state.ratioLabel})`;
  $('#stageScaleLabel').textContent = `Scale ${Math.round(scale * 100)}%`;
}

/* ---------- Load & Mutate Live Iframe Template ---------- */
function getTemplateSrc() {
  const qs = new URLSearchParams();
  if (state.template === 'slide_deck_master.html' || state.template === 'social_carousel_master.html') {
    qs.set('slide', state.slideIndex);
  }
  if (state.template === 'motion_showreel_master.html') {
    qs.set('manual', '1');
  }
  const qStr = qs.toString();
  return `./templates/${state.template}${qStr ? '?' + qStr : ''}`;
}

async function applyBrandToIframe() {
  const iframe = $('#previewFrame');
  const win = iframe.contentWindow;
  if (!win) return;
  const tokens = await getBrandTokens(state.brand);
  const vars = { ...(tokens.css_variables || {}) };
  if (state.accentOverride) {
    vars['--accent-primary'] = state.accentOverride;
  }
  if (typeof win.applyBrandTokens === 'function') {
    win.applyBrandTokens(vars);
  } else {
    Object.entries(vars).forEach(([k, v]) => {
      if (k.startsWith('--')) win.document.documentElement.style.setProperty(k, String(v));
    });
  }
}

function applyZoneAndScrimToIframe() {
  const doc = $('#previewFrame').contentDocument;
  if (!doc) return;
  const target = doc.querySelector('[data-slot="hero-canvas"], [data-slot="safe-zone-stage"]');
  if (!target) return;
  const zoneClasses = ['zone-left-column', 'zone-right-column', 'zone-top-half', 'zone-bottom-bar', 'zone-center'];
  const scrimClasses = ['scrim-left', 'scrim-right', 'scrim-top', 'scrim-bottom', 'scrim-radial', 'scrim-none'];
  target.classList.remove(...zoneClasses, ...scrimClasses);
  target.classList.add(state.zoneClass);
  if (state.template === 'poster_hero_composite.html') {
    target.classList.add(state.scrimClass);
  }
}

function applyHeroImageToIframe() {
  if (!state.selectedHeroUri) return;
  const doc = $('#previewFrame').contentDocument;
  if (!doc) return;
  const img = doc.querySelector('img[data-slot="hero-image"], img[data-slot="cover-hero-image"]');
  if (!img) return;
  // Templates live in ./templates/, whereas asset URIs are relative to ./docs/ (e.g. assets/library/...) or /api/asset/...
  const src = state.selectedHeroUri.startsWith('/') || state.selectedHeroUri.startsWith('http')
    ? state.selectedHeroUri
    : `../${state.selectedHeroUri}`;
  img.setAttribute('src', src);
}

function syncSlotInputsFromIframe() {
  const doc = $('#previewFrame').contentDocument;
  if (!doc) return;
  const getText = (sels) => {
    for (const s of sels) {
      const el = doc.querySelector(s);
      if (el) return el.textContent.trim().replace(/\s+/g, ' ');
    }
    return '';
  };
  $('#slotEyebrow').value = getText(['[data-slot="eyebrow"]', '[data-slot="cover-eyebrow"]']);
  $('#slotHeadline').value = getText(['[data-slot="headline"]', '[data-slot="cover-headline"]', '[data-slot="headline-1"]']);
  $('#slotSubheadline').value = getText(['[data-slot="subheadline"]', '[data-slot="cover-subtitle"]']);
  $('#slotCta').value = getText(['[data-slot="cta"]']);
}

function applySlotEditsToIframe() {
  const doc = $('#previewFrame').contentDocument;
  if (!doc) return;
  const setText = (sels, val) => {
    for (const s of sels) {
      const el = doc.querySelector(s);
      if (el) {
        // Keep nested icon SVG if present on CTA or Eyebrow
        const span = el.querySelector('span:not(.icon-slot)');
        if (span && el.querySelector('svg')) {
          span.textContent = val;
        } else {
          el.textContent = val;
        }
        return;
      }
    }
  };
  if ($('#slotEyebrow').value) setText(['[data-slot="eyebrow"]', '[data-slot="cover-eyebrow"]'], $('#slotEyebrow').value);
  if ($('#slotHeadline').value) setText(['[data-slot="headline"]', '[data-slot="cover-headline"]', '[data-slot="headline-1"]'], $('#slotHeadline').value);
  if ($('#slotSubheadline').value) setText(['[data-slot="subheadline"]', '[data-slot="cover-subtitle"]'], $('#slotSubheadline').value);
  if ($('#slotCta').value) setText(['[data-slot="cta"]'], $('#slotCta').value);
}

function updateInspectorVisibility() {
  const isMotion = state.template === 'motion_showreel_master.html';
  const isSlide = state.template === 'slide_deck_master.html' || state.template === 'social_carousel_master.html';
  const isCarousel = state.template === 'social_carousel_master.html';
  const supportsZones = state.template === 'poster_hero_composite.html' || state.template === 'poster_swiss_grid.html';

  $('#slidePickerGroup').style.display = isSlide ? 'flex' : 'none';
  if ($('#slide4Btn')) $('#slide4Btn').style.display = isCarousel ? 'inline-block' : 'none';
  $('#motionControlsGroup').style.display = isMotion ? 'flex' : 'none';
  $('#zoneSelectWrap').style.display = supportsZones ? 'flex' : 'none';
  $('#stageTplName').textContent = state.template;

  if (isMotion) {
    $('#exportPrimaryBtn').textContent = '🎬 导出 MP4';
    $('#exportSecondaryBtn').textContent = 'GIF';
  } else {
    $('#exportPrimaryBtn').textContent = '✨ 导出 @2x PNG';
    $('#exportSecondaryBtn').textContent = 'PDF';
  }
}

function loadTemplateIntoStage() {
  stopMotionPlayback();
  updateInspectorVisibility();
  const iframe = $('#previewFrame');
  iframe.onload = async () => {
    await applyBrandToIframe();
    applyZoneAndScrimToIframe();
    applyHeroImageToIframe();
    syncSlotInputsFromIframe();
    if (state.template === 'motion_showreel_master.html') {
      const win = iframe.contentWindow;
      if (state.activeTimelineSpec && typeof win.applyTimelineSpec === 'function') {
        win.applyTimelineSpec(state.activeTimelineSpec);
      }
      const spec = win.TIMELINE_SPEC || { duration: 9.0 };
      state.motionDuration = Number(spec.duration) || 9.0;
      $('#timeSlider').max = String(state.motionDuration);
      $('#motionDurLabel').textContent = `${state.motionDuration.toFixed(1)}s`;
      seekMotion(Math.min(state.motionTime, state.motionDuration));
    }
    fitStageToContainer();
  };
  iframe.src = getTemplateSrc();
}

/* ---------- Motion Playback & Client-Side SRT Aligner ---------- */
function seekMotion(t) {
  state.motionTime = Math.max(0, Math.min(state.motionDuration, Number(t) || 0));
  $('#timeSlider').value = String(state.motionTime);
  $('#timeReadout').textContent = `${state.motionTime.toFixed(2)}s`;
  const win = $('#previewFrame').contentWindow;
  if (win && typeof win.renderAt === 'function') {
    win.renderAt(state.motionTime);
  }
}

function stopMotionPlayback() {
  state.motionPlaying = false;
  if (state.motionRafId) cancelAnimationFrame(state.motionRafId);
  state.motionRafId = null;
  state.motionLastTs = null;
  if ($('#playPauseBtn')) $('#playPauseBtn').textContent = '▶ 播放';
}

function toggleMotionPlayback() {
  if (state.motionPlaying) {
    stopMotionPlayback();
    return;
  }
  state.motionPlaying = true;
  $('#playPauseBtn').textContent = '⏸ 暂停';
  state.motionLastTs = performance.now();
  const step = (now) => {
    if (!state.motionPlaying) return;
    const dt = (now - state.motionLastTs) / 1000;
    state.motionLastTs = now;
    let nextT = state.motionTime + dt;
    if (nextT >= state.motionDuration) nextT = 0;
    seekMotion(nextT);
    state.motionRafId = requestAnimationFrame(step);
  };
  state.motionRafId = requestAnimationFrame(step);
}

function parseSrtClientSide(rawText) {
  const blocks = rawText.replace(/\r\n/g, '\n').trim().split(/\n{2,}/);
  const toSec = (s) => {
    const m = s.match(/(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})/);
    if (!m) return 0;
    return Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3]) + Number(m[4].padEnd(3, '0')) / 1000;
  };
  const cues = [];
  for (const b of blocks) {
    const lines = b.split('\n').map((l) => l.trim()).filter(Boolean);
    const arrowIdx = lines.findIndex((l) => l.includes('-->'));
    if (arrowIdx === -1) continue;
    const [a, c] = lines[arrowIdx].split('-->');
    const start = Number(toSec(a).toFixed(3));
    const end = Number(Math.max(toSec(c), start + 0.25).toFixed(3));
    const text = lines.slice(arrowIdx + 1).join(' ').trim();
    if (text) cues.push({ index: cues.length + 1, start, visual_start: Math.max(0, Number((start - 0.06).toFixed(3))), end, text });
  }
  if (!cues.length) return null;
  const dur = Number((cues[cues.length - 1].end + 0.8).toFixed(2));
  const c2 = cues[Math.min(1, cues.length - 1)];
  const c3 = cues[cues.length - 1];
  const s1End = cues.length >= 2 ? Math.max(1.2, c2.visual_start) : dur * 0.33;
  const s2End = cues.length >= 3 ? Math.max(s1End + 1.2, c3.visual_start) : dur * 0.68;
  const shots = [
    { id: 1, name: 'OPENING', start: 0, end: s1End, peak_t: Number((s1End * 0.55).toFixed(2)) },
    { id: 2, name: 'TELEMETRY', start: s1End, end: s2End, peak_t: Number((s1End + (s2End - s1End) * 0.55).toFixed(2)) },
    { id: 3, name: 'OUTRO_CTA', start: s2End, end: dur, peak_t: Number((s2End + (dur - s2End) * 0.55).toFixed(2)) },
  ];
  const sfx_cues = [
    { t: 0.05, type: 'soft_riser_in', reason: 'Opening kinetic title entrance' },
    { t: Number(s1End.toFixed(2)), type: 'air_whoosh_clean', reason: 'Spatial transition into TELEMETRY' },
    { t: Number(s2End.toFixed(2)), type: 'warm_sub_resolve', reason: 'Outro CTA lockup' },
  ];
  return { duration: dur, fps: 30, shots, subtitles: cues, sfx_cues };
}

async function applySrtSync() {
  const srtText = $('#srtInput').value.trim();
  if (!srtText) return showToast('请先粘贴 SRT 字幕内容');
  let spec = null;
  if (state.isLocalStudio) {
    try {
      const resp = await fetch('/api/sync-srt', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ srt: srtText, fps: 30, lead_ms: 60 }),
      });
      if (resp.ok) spec = await resp.json();
    } catch (_) {}
  }
  if (!spec) spec = parseSrtClientSide(srtText);
  if (!spec) return showToast('未能解析到有效的 SRT 时间戳');

  state.activeTimelineSpec = spec;
  state.motionDuration = spec.duration;
  $('#timeSlider').max = String(spec.duration);
  $('#motionDurLabel').textContent = `${spec.duration.toFixed(1)}s`;

  const win = $('#previewFrame').contentWindow;
  if (win && typeof win.applyTimelineSpec === 'function') {
    win.applyTimelineSpec(spec);
    seekMotion(spec.shots[0].peak_t || 1.0);
  }
  // Update quick jump buttons
  const jumpBtns = $$('#shotJumpBtns .seg-btn');
  spec.shots.slice(0, 3).forEach((sh, i) => {
    if (jumpBtns[i]) {
      jumpBtns[i].dataset.t = String(sh.peak_t);
      jumpBtns[i].textContent = `S${sh.id} (${sh.start.toFixed(1)}s)`;
    }
  });
  renderAuditPanel({
    status: 'PASS',
    summary: { error_count: 0, warning_count: (spec.rhythm_warnings || []).length },
    errors: [],
    warnings: (spec.rhythm_warnings || []).map((w) => ({ code: w.code, message: w.message })),
    sfx_cues: spec.sfx_cues || [],
    note: `已对齐 ${spec.subtitles.length} 条字幕，总时长 ${spec.duration}s`,
  });
  showToast(`已对齐 ${spec.subtitles.length} 句口播并生成 ${spec.sfx_cues.length} 个克制音效点`);
}

/* ---------- Live In-Browser & Local Playwright DOM Audit ---------- */
function runClientSideDomAudit() {
  const iframe = $('#previewFrame');
  const doc = iframe.contentDocument;
  const win = iframe.contentWindow;
  if (!doc || !win) return null;

  const viewportW = state.width;
  const viewportH = state.height;
  const safeMarginPx = Math.min(viewportW, viewportH) * 0.06;
  const errors = [];
  const warnings = [];
  let checkedImgs = 0;
  let checkedText = 0;
  let checkedSvgs = 0;

  const isVis = (el) => {
    const cs = win.getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0.5 && r.height > 0.5;
  };

  // 1. Broken / stretched images
  doc.querySelectorAll('img').forEach((img) => {
    if (!isVis(img)) return;
    checkedImgs++;
    if (!img.complete || img.naturalWidth <= 0) {
      errors.push({ code: 'BROKEN_IMAGE', message: `破图：${img.getAttribute('src')}` });
    }
  });

  // 2. Text overflow, safe margin & Refactoring UI checks
  doc.querySelectorAll('*').forEach((el) => {
    if (!isVis(el) || ['SCRIPT', 'STYLE', 'SVG', 'PATH'].includes(el.tagName) || el.closest('[aria-hidden="true"]')) return;
    const txt = Array.from(el.childNodes).filter((n) => n.nodeType === 3).map((n) => n.textContent.trim()).join(' ').trim();
    if (!txt) return;
    const r = el.getBoundingClientRect();
    if (r.top >= viewportH + 4 || r.bottom <= -4) return;
    checkedText++;
    const cs = win.getComputedStyle(el);
    if (cs.display !== 'inline' && el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 2) {
      errors.push({ code: 'TEXT_HORIZONTAL_OVERFLOW', message: `横向溢出：「${txt.slice(0, 28)}」` });
    }
    const range = doc.createRange();
    range.selectNodeContents(el);
    const box = range.getBoundingClientRect();
    const b = box.width > 0 ? box : r;
    if (b.left < safeMarginPx - 2 || b.right > viewportW - safeMarginPx + 2 || b.top < safeMarginPx - 2 || b.bottom > viewportH - safeMarginPx + 2) {
      errors.push({ code: 'SAFE_MARGIN_VIOLATION', message: `超出 6% 安全边距：「${txt.slice(0, 28)}」` });
    }
    const fs = parseFloat(cs.fontSize) || 16;
    const lh = parseFloat(cs.lineHeight);
    if (!Number.isNaN(lh) && fs >= 36 && lh / fs > 1.45) {
      warnings.push({ code: 'HEADLINE_LOOSE_LEADING', message: `大标题行高偏松 (${(lh / fs).toFixed(2)})：「${txt.slice(0, 24)}」` });
    }
  });

  // 3. Icon overscaling check
  doc.querySelectorAll('svg').forEach((svg) => {
    if (!isVis(svg)) return;
    checkedSvgs++;
    const vb = (svg.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
    const r = svg.getBoundingClientRect();
    if (vb.length === 4 && Math.max(vb[2], vb[3]) <= 32 && Math.max(r.width, r.height) > 56) {
      warnings.push({ code: 'ICON_OVERSCALED', message: `小图标 (${vb[2]}×${vb[3]}) 被放大至 ${Math.round(r.width)}px，建议套用 .icon-badge` });
    }
  });

  return {
    status: errors.length === 0 ? 'PASS' : 'FAIL',
    summary: { error_count: errors.length, warning_count: warnings.length, checked_images: checkedImgs, checked_svgs: checkedSvgs, checked_text_elements: checkedText },
    errors,
    warnings,
    sfx_cues: state.template === 'motion_showreel_master.html' ? (state.activeTimelineSpec?.sfx_cues || []) : [],
    note: '浏览器实时 DOM + Refactoring UI 质检',
  };
}

function serializeCurrentIframeHtml() {
  const doc = $('#previewFrame').contentDocument;
  if (!doc) return '';
  return '<!DOCTYPE html>\n' + doc.documentElement.outerHTML;
}

function renderAuditPanel(rep) {
  const badge = $('#auditStatusBadge');
  badge.className = `status-badge ${rep.status === 'PASS' ? 'pass' : 'fail'}`;
  badge.textContent = rep.status;
  const s = rep.summary || {};
  $('#auditStatsText').textContent =
    `${rep.note || ''} · Errors: ${s.error_count ?? 0} · Warnings: ${s.warning_count ?? 0}` +
    (s.checked_text_elements !== undefined ? ` · Checked ${s.checked_images} imgs / ${s.checked_text_elements} text nodes` : '');

  const list = $('#auditList');
  list.innerHTML = '';
  (rep.errors || []).forEach((e) => {
    list.innerHTML += `<div class="audit-item err"><code>${e.code}</code><span>${e.message}</span></div>`;
  });
  (rep.warnings || []).forEach((w) => {
    list.innerHTML += `<div class="audit-item warn"><code>${w.code}</code><span>${w.message}</span></div>`;
  });
  if ((rep.sfx_cues || []).length > 0) {
    const cueStr = rep.sfx_cues.map((c) => `${c.t}s [${c.type}]`).join('  →  ');
    list.innerHTML += `<div class="audit-item"><code>SFX CUES</code><span>${cueStr}</span></div>`;
  }
  if (!list.innerHTML) {
    list.innerHTML = `<div class="audit-item" style="border-left-color:var(--success);"><code>ALL CLEAR</code><span>0 破图、0 溢出、安全边距与 Refactoring UI 规则全部通过。</span></div>`;
  }
}

let _sharedAuditFnSrc = null;

async function ensureSharedAuditEngine() {
  if (_sharedAuditFnSrc !== null) return _sharedAuditFnSrc;
  try {
    const resp = await fetch('./js/audit.js', { cache: 'no-store' });
    if (resp.ok) {
      _sharedAuditFnSrc = await resp.text();
      return _sharedAuditFnSrc;
    }
  } catch (_) {}
  _sharedAuditFnSrc = '';
  return '';
}

async function runSharedIframeAudit() {
  const frame = $('#previewFrame');
  const win = frame.contentWindow;
  if (!win) return null;
  const src = await ensureSharedAuditEngine();
  if (!src) return null;
  try {
    const fn = win.eval(`(${src})`);
    const rep = fn({
      safeMarginPct: 6.0,
      viewportW: state.width,
      viewportH: state.height,
      networkStatusMap: {},
    });
    return {
      status: rep.status,
      summary: rep.summary,
      errors: rep.errors || [],
      warnings: rep.warnings || [],
      sfx_cues: state.template === 'motion_showreel_master.html' ? (state.activeTimelineSpec?.sfx_cues || []) : [],
      note: '共享 design_core/js/audit.js 同源实时质检',
    };
  } catch (_) {
    return null;
  }
}

async function handleRunAudit() {
  if (state.isLocalStudio) {
    showToast('正在调用本地 Playwright 执行真实质检...');
    try {
      const resp = await fetch('/api/audit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          html: serializeCurrentIframeHtml(),
          template: state.template,
          width: state.width,
          height: state.height,
          is_motion: state.template === 'motion_showreel_master.html',
        }),
      });
      if (resp.ok) {
        const data = await resp.json();
        const run0 = data.runs ? data.runs[0] : data;
        renderAuditPanel({
          status: data.overall_status || run0.status,
          summary: run0.summary || { error_count: data.total_errors, warning_count: data.total_warnings },
          errors: run0.errors || [],
          warnings: run0.warnings || [],
          sfx_cues: state.template === 'motion_showreel_master.html' ? (state.activeTimelineSpec?.sfx_cues || []) : [],
          note: '本地 Playwright Chromium 完整质检',
        });
        showToast(`Playwright 质检完成：${data.overall_status}`);
        return;
      }
    } catch (_) {}
  }
  const rep = (await runSharedIframeAudit()) || runClientSideDomAudit();
  if (rep) {
    renderAuditPanel(rep);
    showToast(`实时 DOM 质检完成：${rep.status}`);
  }
}

function handleDownloadHtml() {
  const html = serializeCurrentIframeHtml();
  const blob = new Blob([html], { type: 'text/html;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `assembled_${state.template}`;
  a.click();
  URL.revokeObjectURL(a.href);
  showToast('已导出当前装配完成的 HTML 源码');
}

async function handleExport(format) {
  if (!state.isLocalStudio) {
    showToast(`静态模式下已为你切换至「Docs 架构与安装」查看本地 ${format.toUpperCase()} 导出命令`);
    switchTab('docs');
    return;
  }
  showToast(`正在通过本地引擎渲染 ${format.toUpperCase()}，请稍候...`);
  try {
    const resp = await fetch('/api/export', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        html: serializeCurrentIframeHtml(),
        template: state.template,
        width: state.width,
        height: state.height,
        format,
        is_motion: state.template === 'motion_showreel_master.html',
        srt: state.template === 'motion_showreel_master.html' ? $('#srtInput').value : null,
      }),
    });
    const data = await resp.json();
    if (!resp.ok || !data.download_url) {
      return showToast(`导出失败：${data.error || '未知错误'}`);
    }
    const a = document.createElement('a');
    a.href = data.download_url;
    a.download = data.filename || `export.${format}`;
    a.click();
    showToast(`✅ ${format.toUpperCase()} 导出成功，已触发下载`);
  } catch (err) {
    showToast(`导出请求失败：${err.message}`);
  }
}

/* ---------- TAB 2: ASSET VAULT ---------- */
async function loadAssetsCatalog() {
  if (state.isLocalStudio) {
    const qs = new URLSearchParams({
      query: $('#assetSearchInput').value.trim(),
      type: $('#assetTypeFilter').value,
      brightness: $('#assetBriFilter').value,
      prefer_zone: $('#assetZoneFilter').value,
      target_hex: $('#useColorSort').checked ? $('#assetColorFilter').value : '',
      top_k: '30',
    });
    try {
      const resp = await fetch(`/api/assets?${qs.toString()}`);
      if (resp.ok) {
        const data = await resp.json();
        state.assetsCatalog = data.results || [];
        renderAssetCards(state.assetsCatalog);
        return;
      }
    } catch (_) {}
  }

  // Static Playground fallback: load docs/assets_manifest.json + live CIE Lab & zone ranking
  const resp = await fetch('./assets_manifest.json');
  const data = await resp.json();
  let list = [...(data.assets || [])];

  const q = $('#assetSearchInput').value.trim().toLowerCase();
  const typeF = $('#assetTypeFilter').value;
  const briF = $('#assetBriFilter').value;
  const zoneF = $('#assetZoneFilter').value;
  const useColor = $('#useColorSort').checked;
  const targetHex = $('#assetColorFilter').value;

  if (typeF && typeF !== 'any') {
    list = list.filter((a) => (typeF === 'svg' ? a.format === 'svg' : a.asset_type === typeF));
  }
  if (briF) {
    list = list.filter((a) => (briF === 'dark' ? a.brightness_score < 45 : briF === 'light' ? a.brightness_score > 60 : a.brightness_score >= 45 && a.brightness_score <= 60));
  }
  if (q) {
    const toks = q.split(/\s+/);
    list = list.filter((a) => {
      const hay = `${a.filename} ${a.tags} ${a.folder_category} ${a.asset_type}`.toLowerCase();
      return toks.some((t) => hay.includes(t));
    });
  }

  list = list.map((a) => {
    let score = 0.6;
    let minDe = null;
    if (useColor && a.dominant_hex_list?.length) {
      minDe = Math.min(...a.dominant_hex_list.map((h) => deltaELab(targetHex, h)));
      score = Math.exp(-minDe / 38);
    }
    if (zoneF && a.best_safe_zone === zoneF) score += 0.35;
    return { ...a, _score: Number(score.toFixed(3)), _minDe: minDe !== null ? Number(minDe.toFixed(1)) : null };
  });
  list.sort((a, b) => b._score - a._score);
  state.assetsCatalog = list;
  renderAssetCards(list);
}

function buildHeatmapHtml(grid) {
  if (!Array.isArray(grid) || grid.length !== 3) return '';
  const flat = grid.flat();
  const maxV = Math.max(...flat, 1);
  return flat.map((v) => {
    const norm = v / maxV;
    const bg = norm < 0.25
      ? 'rgba(16, 185, 129, 0.42)'
      : norm < 0.6
        ? 'rgba(245, 158, 11, 0.42)'
        : 'rgba(239, 68, 68, 0.48)';
    return `<div class="hm-cell" style="background:${bg};">${v.toFixed(1)}</div>`;
  }).join('');
}

function renderAssetCards(assets) {
  const grid = $('#assetGrid');
  if (!assets.length) {
    grid.innerHTML = `<div style="color:var(--text-muted);padding:32px;">未找到符合条件的素材，请放宽筛选条件。</div>`;
    return;
  }
  grid.innerHTML = assets.map((a) => {
    const isSvg = a.format === 'svg';
    const thumbSrc = a.preview_url || `./${a.uri}`;
    const swatches = (a.dominant_hex_list || []).map((hx) =>
      `<span class="hex-chip"><i style="background:${hx};"></i>${hx}</span>`
    ).join('');
    const hmHtml = buildHeatmapHtml(a.grid_3x3_edge_variance);
    const deBadge = a._minDe !== null && a._minDe !== undefined
      ? ` · ΔE ${a._minDe}`
      : (a.score_breakdown?.min_delta_e !== undefined ? ` · ΔE ${a.score_breakdown.min_delta_e}` : '');
    const fname = a.filename || a.uri.split('/').pop();

    return `
      <article class="asset-card" data-uri="${a.preview_url || a.uri}" data-zone="${a.best_safe_zone || 'left-column'}" data-bri="${a.brightness_score ?? 50}">
        <div class="asset-thumb-wrap ${isSvg ? 'is-svg' : ''}">
          <img src="${thumbSrc}" alt="${fname}" loading="lazy" />
          ${hmHtml ? `<div class="heatmap-overlay">${hmHtml}</div>` : ''}
        </div>
        <div class="asset-body">
          <div class="asset-name">${fname}</div>
          <div class="asset-meta-row">
            <span>${a.width}×${a.height} (${a.aspect_ratio_label})</span>
            <span>明暗 ${a.brightness_score} · 安全区 ${a.best_safe_zone || 'center'}${deBadge}</span>
          </div>
          <div class="swatch-row">${swatches || '<span class="hex-chip">currentColor SVG</span>'}</div>
          <div class="asset-actions">
            ${a.asset_type === 'bg' ? `<button class="btn-primary apply-asset-btn" style="flex:1;">应用到画布并对齐安全区</button>` : `<button class="btn-secondary copy-uri-btn" style="flex:1;">复制素材路径</button>`}
            ${hmHtml ? `<button class="btn-secondary toggle-hm-btn" title="显示 3×3 边缘方差安全区热力图">3×3 热力图</button>` : ''}
          </div>
        </div>
      </article>
    `;
  }).join('');

  $$('.toggle-hm-btn').forEach((btn) => {
    btn.onclick = () => btn.closest('.asset-card').classList.toggle('show-heatmap');
  });
  $$('.apply-asset-btn').forEach((btn) => {
    btn.onclick = () => {
      const card = btn.closest('.asset-card');
      const uri = card.dataset.uri;
      const zone = card.dataset.zone || 'left-column';
      const bri = parseFloat(card.dataset.bri || '50');
      state.selectedHeroUri = uri;
      const mapScrim = {
        'left-column': 'scrim-left',
        'right-column': 'scrim-right',
        'top-half': 'scrim-top',
        'top-bar': 'scrim-top',
        'bottom-bar': 'scrim-bottom',
        'bottom-half': 'scrim-bottom',
        'center': 'scrim-radial',
      };
      state.zoneClass = zone.startsWith('zone-') ? zone : `zone-${zone}`;
      state.scrimClass = mapScrim[zone] || 'scrim-left';
      if (bri > 62) {
        state.brand = 'editorial_minimal';
      } else if (bri < 35) {
        state.brand = 'default_tech';
      }
      $$('#brandCards .brand-btn').forEach((b) => b.classList.toggle('active', b.dataset.brand === state.brand));
      switchTab('studio');
      loadTemplateIntoStage();
      showToast(`已载入底图并自动对齐安全区 ${zone}`);
    };
  });
  $$('.copy-uri-btn').forEach((btn) => {
    btn.onclick = () => {
      const uri = btn.closest('.asset-card').dataset.uri;
      navigator.clipboard?.writeText(uri);
      showToast(`已复制路径：${uri}`);
    };
  });
}

async function handleAssetUpload(file) {
  if (!state.isLocalStudio) {
    showToast('上传入库需在本地运行 python3 web_studio/server.py');
    switchTab('docs');
    return;
  }
  const fd = new FormData();
  fd.append('file', file);
  showToast(`正在上传并提取 ${file.name} 的主色与 3×3 安全区...`);
  try {
    const resp = await fetch('/api/upload', { method: 'POST', body: fd });
    const data = await resp.json();
    if (!resp.ok) return showToast(`上传失败：${data.error}`);
    showToast(`✅ 已入库：${file.name}`);
    await detectBackend();
    await loadAssetsCatalog();
  } catch (err) {
    showToast(`上传异常：${err.message}`);
  }
}

/* ---------- TAB 3: DESIGN TOKENS VIEWER ---------- */
async function renderTokenViewer(brandId) {
  state.tokenViewerBrand = brandId;
  $$('#tokenViewBrandBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.brand === brandId));
  const tokens = await getBrandTokens(brandId);
  const vars = tokens.css_variables || {};

  const makeRamp = (prefix, containerSel) => {
    const entries = Object.entries(vars).filter(([k]) => k.startsWith(prefix));
    $(containerSel).innerHTML = entries.map(([k, v]) => `
      <div class="ramp-tile" data-copy="${k}: ${v};">
        <div class="ramp-swatch" style="background:${v};"></div>
        <div class="ramp-info">
          <div class="ramp-name">${k.replace('--', '')}</div>
          <div class="ramp-hex">${v}</div>
        </div>
      </div>
    `).join('');
  };

  makeRamp('--neutral-', '#neutralRampGrid');
  makeRamp('--primary-', '#primaryRampGrid');

  const elevEntries = [1, 2, 3, 4, 5].map((lvl) => [`--elevation-${lvl}`, vars[`--elevation-${lvl}`]]);
  $('#elevationGrid').innerHTML = elevEntries.map(([k, v]) => `
    <div class="elev-demo" style="background:${vars['--bg-surface']};color:${vars['--text-primary']};box-shadow:${v};border:1px solid ${vars['--border-subtle']};">
      ${k}
    </div>
  `).join('');

  $$('.ramp-tile').forEach((tile) => {
    tile.onclick = () => {
      navigator.clipboard?.writeText(tile.dataset.copy);
      showToast(`已复制 ${tile.dataset.copy}`);
    };
  });
}

/* ---------- Tab Switching & Event Wiring ---------- */
function switchTab(tabId) {
  $$('.nav-tab').forEach((b) => b.classList.toggle('active', b.dataset.tab === tabId));
  $$('.view-pane').forEach((p) => p.classList.toggle('active', p.id === `pane-${tabId}`));
  if (tabId === 'studio') setTimeout(fitStageToContainer, 30);
  if (tabId === 'assets') loadAssetsCatalog();
  if (tabId === 'tokens') renderTokenViewer(state.tokenViewerBrand);
}

function bindTemplateButtons() {
  $$('#templateList .tpl-btn').forEach((btn) => {
    btn.onclick = () => {
      $$('#templateList .tpl-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.template = btn.dataset.tpl;
      state.selectedHeroUri = null;
      state.slideIndex = '1';
      $$('#slideBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.slide === '1'));
      if (btn.dataset.w && btn.dataset.h) {
        state.width = Number(btn.dataset.w);
        state.height = Number(btn.dataset.h);
        state.ratioLabel = btn.dataset.ratio || `${state.width}x${state.height}`;
        $$('#ratioBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.label === state.ratioLabel));
      }
      loadTemplateIntoStage();
    };
  });
}

async function hydrateTemplatesFromManifest() {
  try {
    const url = state.isLocalStudio ? '/api/templates' : './templates/manifest.json';
    const resp = await fetch(url, { cache: 'no-store' });
    if (!resp.ok) return;
    const data = await resp.json();
    const list = data.templates || [];
    if (!list.length) return;
    const host = $('#templateList');
    host.innerHTML = list
      .map(
        (t) => `
      <button class="tpl-btn ${t.file === state.template ? 'active' : ''}" data-tpl="${t.file}" data-w="${t.width}" data-h="${t.height}" data-ratio="${t.ratio}">
        <div>
          <div class="tpl-title">${t.title}</div>
          <div class="tpl-sub">${t.subtitle || ''}</div>
        </div>
        <span class="tpl-tag">${t.tag || 'STATIC'}</span>
      </button>`
      )
      .join('');
    bindTemplateButtons();
  } catch (_) {
    // Fallback cleanly to static HTML list
  }
}

function wireEvents() {
  $$('.nav-tab').forEach((btn) => {
    btn.onclick = () => switchTab(btn.dataset.tab);
  });

  bindTemplateButtons();

  $$('#slideBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => {
      $$('#slideBtns .seg-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.slideIndex = btn.dataset.slide;
      loadTemplateIntoStage();
    };
  });

  $$('#brandCards .brand-btn').forEach((btn) => {
    btn.onclick = async () => {
      $$('#brandCards .brand-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.brand = btn.dataset.brand;
      state.accentOverride = null;
      const t = await getBrandTokens(state.brand);
      const acc = t.css_variables['--accent-primary'] || '#38BDF8';
      $('#accentOverride').value = acc;
      $('#accentHexLabel').textContent = acc;
      await applyBrandToIframe();
    };
  });

  $('#accentOverride').oninput = async (e) => {
    state.accentOverride = e.target.value.toUpperCase();
    $('#accentHexLabel').textContent = state.accentOverride;
    await applyBrandToIframe();
  };

  $('#resetBrandBtn').onclick = async () => {
    state.accentOverride = null;
    const t = await getBrandTokens(state.brand);
    const acc = t.css_variables['--accent-primary'] || '#38BDF8';
    $('#accentOverride').value = acc;
    $('#accentHexLabel').textContent = acc;
    await applyBrandToIframe();
    showToast('已恢复默认 Brand Token');
  };

  $$('#ratioBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => {
      $$('#ratioBtns .seg-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.width = Number(btn.dataset.w);
      state.height = Number(btn.dataset.h);
      state.ratioLabel = btn.dataset.label;
      fitStageToContainer();
    };
  });

  $('#zoneSelect').onchange = (e) => {
    const [z, sc] = e.target.value.split('|');
    state.zoneClass = `zone-${z}`;
    state.scrimClass = sc;
    applyZoneAndScrimToIframe();
  };

  ['#slotEyebrow', '#slotHeadline', '#slotSubheadline', '#slotCta'].forEach((sel) => {
    $(sel).oninput = applySlotEditsToIframe;
  });

  // Motion controls
  $('#playPauseBtn').onclick = toggleMotionPlayback;
  $('#timeSlider').oninput = (e) => {
    stopMotionPlayback();
    seekMotion(e.target.value);
  };
  $$('#shotJumpBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => {
      stopMotionPlayback();
      seekMotion(btn.dataset.t);
    };
  });
  $('#applySrtBtn').onclick = applySrtSync;

  // Stage actions
  $('#runAuditBtn').onclick = handleRunAudit;
  $('#downloadHtmlBtn').onclick = handleDownloadHtml;
  $('#exportPrimaryBtn').onclick = () => handleExport(state.template === 'motion_showreel_master.html' ? 'mp4' : 'png');
  $('#exportSecondaryBtn').onclick = () => handleExport(state.template === 'motion_showreel_master.html' ? 'gif' : 'pdf');

  // Asset vault controls
  ['#assetSearchInput', '#assetTypeFilter', '#assetBriFilter', '#assetZoneFilter', '#assetColorFilter', '#useColorSort'].forEach((sel) => {
    $(sel).oninput = loadAssetsCatalog;
    $(sel).onchange = loadAssetsCatalog;
  });
  $('#refreshAssetsBtn').onclick = loadAssetsCatalog;
  $('#uploadAssetBtn').onclick = () => {
    if (!state.isLocalStudio) {
      showToast('上传入库需启动本地 python3 web_studio/server.py');
      switchTab('docs');
      return;
    }
    $('#assetUploadInput').click();
  };
  $('#assetUploadInput').onchange = (e) => {
    if (e.target.files?.[0]) handleAssetUpload(e.target.files[0]);
    e.target.value = '';
  };

  // Tokens viewer
  $$('#tokenViewBrandBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => renderTokenViewer(btn.dataset.brand);
  });

  // Copy buttons
  $$('[data-copy-target]').forEach((btn) => {
    btn.onclick = () => {
      const txt = document.getElementById(btn.dataset.copyTarget)?.textContent || '';
      navigator.clipboard?.writeText(txt);
      showToast('已复制到剪贴板');
    };
  });

  new ResizeObserver(fitStageToContainer).observe($('#stageWrap'));
}

/* ---------- Boot ---------- */
(async function boot() {
  wireEvents();
  await detectBackend();
  await hydrateTemplatesFromManifest();
  loadTemplateIntoStage();
})();
