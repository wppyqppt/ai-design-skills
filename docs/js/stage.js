/* ============================================================================
   Stage Controller: Responsive Zoom, 6% Safe Guides, Dynamic [data-slot]
   Two-Way Inspector + Direct Canvas Inline Editing, Undo/Redo, Brand Injection
   ============================================================================ */

import {
  $,
  $$,
  clearHistory,
  getBrandTokens,
  pushSnapshot,
  showToast,
  state,
  updateHistoryButtons,
} from './state.js';
import { seekMotion, stopMotionPlayback } from './motion_panel.js';

export function getActiveTemplateMeta() {
  if (state.activeTemplateMeta && (state.activeTemplateMeta.filename === state.template || state.activeTemplateMeta.file === state.template)) {
    return state.activeTemplateMeta;
  }
  const found = state.templatesRegistry.find(
    (t) => t.filename === state.template || t.file === state.template || t.id === state.template
  );
  if (found) state.activeTemplateMeta = found;
  return found || null;
}

export function getTemplateSrc() {
  const meta = getActiveTemplateMeta();
  const qs = new URLSearchParams();
  const supportsSlides = meta
    ? Boolean(meta.supports_slides)
    : state.template === 'slide_deck_master.html' || state.template === 'social_carousel_master.html';
  const isMotion = meta ? Boolean(meta.is_motion) : state.template === 'motion_showreel_master.html';
  if (supportsSlides) qs.set('slide', state.slideIndex);
  if (isMotion) qs.set('manual', '1');
  const qStr = qs.toString();
  return `./templates/${state.template}${qStr ? '?' + qStr : ''}`;
}

export function fitStageToContainer() {
  const wrap = $('#stageWrap');
  const shell = $('#stageShell');
  const iframe = $('#previewFrame');
  if (!wrap || !shell || !iframe) return;

  const availW = Math.max(240, wrap.clientWidth - 48);
  const availH = Math.max(180, wrap.clientHeight - 48);
  const fitScale = Math.min(availW / state.width, availH / state.height, 1);
  const scale = state.zoomMode === 'fit' ? fitScale : Math.max(0.2, Math.min(1.5, Number(state.zoomMode) || fitScale));
  state.currentScale = scale;

  shell.style.width = `${Math.round(state.width * scale)}px`;
  shell.style.height = `${Math.round(state.height * scale)}px`;
  iframe.style.width = `${state.width}px`;
  iframe.style.height = `${state.height}px`;
  iframe.style.transform = `scale(${scale.toFixed(4)})`;

  $('#stageResLabel').textContent = `${state.width} × ${state.height} (${state.ratioLabel})`;
  $('#stageScaleLabel').textContent = `${Math.round(scale * 100)}%`;
  renderSafeMarginOverlay();
}

export function setZoomMode(mode) {
  state.zoomMode = mode;
  $$('#zoomControls .zoom-btn').forEach((b) => {
    b.classList.toggle('active', String(b.dataset.zoom) === String(mode));
  });
  fitStageToContainer();
}

export function stepZoom(delta) {
  const next = Math.max(0.25, Math.min(1.5, Math.round((state.currentScale + delta) * 100) / 100));
  setZoomMode(next);
}

/* ---------- 6% Short-Edge Safe Margin Overlay ---------- */
export function renderSafeMarginOverlay() {
  const overlay = $('#safeGuideOverlay');
  if (!overlay) return;
  overlay.style.display = state.showSafeGuides ? 'block' : 'none';
  if (!state.showSafeGuides) return;

  const shortEdge = Math.min(state.width, state.height);
  const marginPx = shortEdge * 0.06;
  const pctX = ((marginPx / state.width) * 100).toFixed(2);
  const pctY = ((marginPx / state.height) * 100).toFixed(2);
  overlay.style.setProperty('--guide-x', `${pctX}%`);
  overlay.style.setProperty('--guide-y', `${pctY}%`);
  const badge = overlay.querySelector('.safe-guide-badge');
  if (badge) badge.textContent = `6% SAFE MARGIN (${Math.round(marginPx)}px)`;
}

export function toggleSafeGuides() {
  state.showSafeGuides = !state.showSafeGuides;
  const btn = $('#toggleGuidesBtn');
  if (btn) btn.classList.toggle('is-active', state.showSafeGuides);
  renderSafeMarginOverlay();
}

/* ---------- Clean HTML Serialization (strips studio helper overlays) ---------- */
export function serializeCurrentIframeHtml() {
  const doc = $('#previewFrame')?.contentDocument;
  if (!doc) return '';
  const clone = doc.documentElement.cloneNode(true);
  clone.querySelectorAll('#ads-studio-helper-style, .ads-audit-highlight-box').forEach((n) => n.remove());
  clone.querySelectorAll('[contenteditable]').forEach((el) => el.removeAttribute('contenteditable'));
  clone.querySelectorAll('[data-ads-uid]').forEach((el) => el.removeAttribute('data-ads-uid'));
  clone.querySelectorAll('.ads-inline-editable').forEach((el) => el.classList.remove('ads-inline-editable'));
  return '<!DOCTYPE html>\n' + clone.outerHTML;
}

export function restoreHtmlIntoIframe(html) {
  const iframe = $('#previewFrame');
  if (!iframe || !html) return;
  iframe.onload = () => {
    buildDynamicSlotsPanel();
    enableCanvasInlineEditing();
    fitStageToContainer();
  };
  iframe.srcdoc = html;
}

export function performUndo() {
  if (!state.undoStack.length) return;
  const current = serializeCurrentIframeHtml();
  if (current) state.redoStack.push(current);
  const prev = state.undoStack.pop();
  updateHistoryButtons();
  restoreHtmlIntoIframe(prev);
  showToast('↩ 已撤销上一步画布修改');
}

export function performRedo() {
  if (!state.redoStack.length) return;
  const current = serializeCurrentIframeHtml();
  if (current) state.undoStack.push(current);
  const next = state.redoStack.pop();
  updateHistoryButtons();
  restoreHtmlIntoIframe(next);
  showToast('↪ 已重做画布修改');
}

/* ---------- Brand / Zone / Hero Injection ---------- */
export async function applyBrandToIframe(recordHistory = false) {
  const iframe = $('#previewFrame');
  const win = iframe?.contentWindow;
  if (!win) return;
  if (recordHistory) pushSnapshot(serializeCurrentIframeHtml());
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

export function applyZoneAndScrimToIframe() {
  const doc = $('#previewFrame')?.contentDocument;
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
  const cleanZone = state.zoneClass.replace(/^zone-/, '');
  const metaBottom = doc.querySelector('[data-slot="meta-bottom-left"]');
  if (metaBottom && /SAFE ZONE:/i.test(metaBottom.textContent || '')) {
    metaBottom.textContent = `SAFE ZONE: ${cleanZone.toUpperCase()} // AUTO SCRIM ACTIVE`;
  }
  const zoneSel = $('#zoneSelect');
  const expectedVal = `${cleanZone}|${state.scrimClass}`;
  if (zoneSel && Array.from(zoneSel.options).some((o) => o.value === expectedVal)) {
    zoneSel.value = expectedVal;
  }
}

export function applyHeroImageToIframe() {
  if (!state.selectedHeroUri) return;
  const doc = $('#previewFrame')?.contentDocument;
  if (!doc) return;
  const img = doc.querySelector('img[data-slot="hero-image"], img[data-slot="cover-hero-image"]');
  if (!img) return;
  const src =
    state.selectedHeroUri.startsWith('/') || state.selectedHeroUri.startsWith('http')
      ? state.selectedHeroUri
      : `../${state.selectedHeroUri}`;
  img.setAttribute('src', src);
}

/* ---------- Dynamic [data-slot] Discovery & Direct Inline Canvas Editing ---------- */
function readSlotText(el) {
  const span = el.querySelector('span:not(.icon-slot)');
  if (span && el.querySelector('svg')) return span.textContent.trim();
  return el.textContent.trim().replace(/\s+/g, ' ');
}

function writeSlotText(el, val) {
  const span = el.querySelector('span:not(.icon-slot)');
  if (span && el.querySelector('svg')) {
    span.textContent = val;
  } else {
    el.textContent = val;
  }
}

function isEditableTextSlot(el) {
  if (!el) return false;
  if (['IMG', 'SVG', 'VIDEO', 'CANVAS'].includes(el.tagName)) return false;
  const slot = el.getAttribute('data-slot') || '';
  if (['hero-canvas', 'safe-zone-stage', 'hero-image', 'cover-hero-image'].includes(slot)) return false;
  // Skip large structural containers that hold nested [data-slot] children
  if (el.querySelector('[data-slot]')) return false;
  const txt = readSlotText(el);
  return txt.length > 0;
}

function formatSlotLabel(slotName) {
  return slotName.replace(/[-_]+/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

export function buildDynamicSlotsPanel() {
  const doc = $('#previewFrame')?.contentDocument;
  const host = $('#dynamicSlotsHost');
  const countEl = $('#slotCountBadge');
  if (!doc || !host) return;

  const activeScope = doc.querySelector('.slide-page.is-active') || doc.body;
  const slotEls = Array.from(activeScope.querySelectorAll('[data-slot]')).filter(isEditableTextSlot);
  if (countEl) countEl.textContent = `${slotEls.length} 项`;

  if (!slotEls.length) {
    host.innerHTML = `<div class="tpl-empty">当前母版无可编辑文本槽位，可直接在画布双击任意文字修改。</div>`;
    return;
  }

  host.innerHTML = slotEls
    .map((el, idx) => {
      const key = el.getAttribute('data-slot');
      const val = readSlotText(el);
      const isLong = val.length > 36 || el.tagName === 'P';
      const safeVal = val.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
      return `
        <div class="field">
          <label for="dyn-slot-${idx}">${formatSlotLabel(key)} <code>${key}</code></label>
          ${
            isLong
              ? `<textarea id="dyn-slot-${idx}" data-slot-target="${key}" rows="2">${safeVal}</textarea>`
              : `<input type="text" id="dyn-slot-${idx}" data-slot-target="${key}" value="${safeVal}" />`
          }
        </div>
      `;
    })
    .join('');

  host.querySelectorAll('[data-slot-target]').forEach((input) => {
    let snapTaken = false;
    input.onfocus = () => {
      snapTaken = false;
    };
    input.oninput = () => {
      if (!snapTaken) {
        pushSnapshot(serializeCurrentIframeHtml());
        snapTaken = true;
      }
      const key = input.dataset.slotTarget;
      const liveDoc = $('#previewFrame')?.contentDocument;
      if (!liveDoc) return;
      const scope = liveDoc.querySelector('.slide-page.is-active') || liveDoc.body;
      const target = scope.querySelector(`[data-slot="${key}"]`);
      if (target) writeSlotText(target, input.value);
    };
  });
}

export function enableCanvasInlineEditing() {
  const doc = $('#previewFrame')?.contentDocument;
  if (!doc) return;

  let helperStyle = doc.getElementById('ads-studio-helper-style');
  if (!helperStyle) {
    helperStyle = doc.createElement('style');
    helperStyle.id = 'ads-studio-helper-style';
    helperStyle.textContent = `
      .ads-inline-editable { cursor: text; transition: outline 120ms ease; }
      .ads-inline-editable:hover { outline: 1.5px dashed rgba(56, 189, 248, 0.72); outline-offset: 3px; }
      .ads-inline-editable:focus { outline: 2px solid #38BDF8; outline-offset: 3px; }
      @keyframes adsPulseRed {
        0%, 100% { box-shadow: 0 0 0 3px rgba(248, 113, 113, 0.95), 0 0 24px rgba(248, 113, 113, 0.55); }
        50% { box-shadow: 0 0 0 6px rgba(248, 113, 113, 0.45), 0 0 36px rgba(248, 113, 113, 0.8); }
      }
      .ads-audit-highlight-box {
        position: fixed;
        pointer-events: none;
        z-index: 2147483647;
        border: 2.5px solid #F87171;
        background: rgba(248, 113, 113, 0.14);
        border-radius: 6px;
        animation: adsPulseRed 0.9s ease-in-out 3;
      }
    `;
    doc.head.appendChild(helperStyle);
  }

  const normalizeElementWhitespace = (el) => {
    // Prevent Chromium `contenteditable="plaintext-only"` from rendering HTML indentation as visible leading spaces!
    const textNodes = Array.from(el.childNodes).filter((n) => n.nodeType === 3);
    textNodes.forEach((node, idx) => {
      let s = (node.textContent || '').replace(/\s+/g, ' ');
      if (idx === 0) s = s.replace(/^\s+/, '');
      if (idx === textNodes.length - 1) s = s.replace(/\s+$/, '');
      node.textContent = s;
    });
  };

  const scope = doc.querySelector('.slide-page.is-active') || doc.body;
  const targets = Array.from(scope.querySelectorAll('[data-slot]')).filter(isEditableTextSlot);
  targets.forEach((el) => {
    el.classList.add('ads-inline-editable');
    if (!state.inlineEditEnabled) {
      el.removeAttribute('contenteditable');
      return;
    }
    normalizeElementWhitespace(el);
    el.setAttribute('contenteditable', 'plaintext-only');
    if (el.dataset._adsBound) return;
    el.dataset._adsBound = '1';
    el.addEventListener('focus', () => {
      pushSnapshot(serializeCurrentIframeHtml());
    });
    el.addEventListener('input', () => {
      const key = el.getAttribute('data-slot');
      const mirror = document.querySelector(`#dynamicSlotsHost [data-slot-target="${key}"]`);
      if (mirror) mirror.value = readSlotText(el);
    });
  });
}

/* ---------- Highlight Element in Canvas from Audit Panel ---------- */
export function highlightElementInCanvas(selector) {
  const doc = $('#previewFrame')?.contentDocument;
  if (!doc || !selector) return;
  doc.querySelectorAll('.ads-audit-highlight-box').forEach((n) => n.remove());

  const cleanSel = selector.split('<->')[0].trim();
  let target = null;
  try {
    target = doc.querySelector(cleanSel);
  } catch (_) {}
  if (!target) {
    showToast(`未在画布中定位到 ${cleanSel}`);
    return;
  }

  const rect = target.getBoundingClientRect();
  const box = doc.createElement('div');
  box.className = 'ads-audit-highlight-box';
  box.style.left = `${Math.max(0, rect.left - 4)}px`;
  box.style.top = `${Math.max(0, rect.top - 4)}px`;
  box.style.width = `${Math.max(16, rect.width + 8)}px`;
  box.style.height = `${Math.max(16, rect.height + 8)}px`;
  doc.body.appendChild(box);
  setTimeout(() => box.remove(), 3000);
}

/* ---------- Inspector Visibility & Template Loader ---------- */
export function updateInspectorVisibility() {
  const meta = getActiveTemplateMeta();
  const isMotion = meta ? Boolean(meta.is_motion) : state.template === 'motion_showreel_master.html';
  const isSlide = meta
    ? Boolean(meta.supports_slides)
    : state.template === 'slide_deck_master.html' || state.template === 'social_carousel_master.html';
  const slideCount = meta
    ? Math.max(1, Number(meta.slide_count || 1))
    : state.template === 'social_carousel_master.html'
      ? 4
      : 3;
  const supportsZones = meta
    ? Boolean(meta.supports_safe_zone)
    : state.template === 'poster_hero_composite.html' || state.template === 'poster_swiss_grid.html';

  const slideGroup = $('#slidePickerGroup');
  if (slideGroup) {
    slideGroup.style.display = isSlide ? 'flex' : 'none';
    if (isSlide) {
      if ($('#slideCountBadge')) $('#slideCountBadge').textContent = `${slideCount} 页`;
      const btnHost = $('#slideBtns');
      btnHost.innerHTML = Array.from({ length: slideCount }, (_, idx) => {
        const n = String(idx + 1);
        return `<button class="seg-btn ${state.slideIndex === n ? 'active' : ''}" data-slide="${n}">${n.padStart(2, '0')}</button>`;
      }).join('');
      $$('#slideBtns .seg-btn').forEach((btn) => {
        btn.onclick = () => {
          $$('#slideBtns .seg-btn').forEach((b) => b.classList.remove('active'));
          btn.classList.add('active');
          state.slideIndex = btn.dataset.slide;
          loadTemplateIntoStage();
        };
      });
    }
  }

  $('#motionControlsGroup').style.display = isMotion ? 'flex' : 'none';
  $('#zoneSelectWrap').style.display = supportsZones ? 'flex' : 'none';
  $('#stageTplName').textContent = state.template;

  if (isMotion) {
    $('#exportPrimaryBtn').textContent = '🎬 导出 MP4';
    $('#exportSecondaryBtn').textContent = 'GIF';
    if ($('#exportPptxBtn')) $('#exportPptxBtn').style.display = 'none';
    if ($('#autoFixBtn')) $('#autoFixBtn').style.display = 'none';
  } else {
    $('#exportPrimaryBtn').textContent = '✨ 导出 @2x PNG';
    $('#exportSecondaryBtn').textContent = 'PDF';
    if ($('#exportPptxBtn')) $('#exportPptxBtn').style.display = 'inline-flex';
    if ($('#autoFixBtn')) $('#autoFixBtn').style.display = 'inline-flex';
  }
}

export function readCurrentSlotsMap() {
  const doc = $('#previewFrame')?.contentDocument;
  if (!doc) return {};
  const scope = doc.querySelector('.slide-page.is-active') || doc.body;
  const out = {};
  Array.from(scope.querySelectorAll('[data-slot]'))
    .filter(isEditableTextSlot)
    .forEach((el) => {
      out[el.getAttribute('data-slot')] = readSlotText(el);
    });
  return out;
}

export function applySlotsPatchToIframe(slotMap) {
  const doc = $('#previewFrame')?.contentDocument;
  if (!doc || !slotMap) return 0;
  const scope = doc.querySelector('.slide-page.is-active') || doc.body;
  let updated = 0;
  Object.entries(slotMap).forEach(([key, val]) => {
    if (!val) return;
    const target = scope.querySelector(`[data-slot="${key}"]`);
    if (target) {
      writeSlotText(target, String(val));
      updated++;
    }
  });
  buildDynamicSlotsPanel();
  enableCanvasInlineEditing();
  return updated;
}

export function resetAuditPanel() {
  state.lastAuditReport = null;
  const badge = $('#auditStatusBadge');
  if (badge) {
    badge.className = 'status-badge idle';
    badge.textContent = 'READY';
  }
  const stats = $('#auditStatsText');
  if (stats) {
    stats.textContent = '点击「🔍 质检」检查破图/溢出/安全边距/对比度，点击诊断条目可在画布红框定位';
  }
  const list = $('#auditList');
  if (list) list.innerHTML = '';
}

export function loadTemplateIntoStage(onReady = null) {
  stopMotionPlayback();
  clearHistory();
  resetAuditPanel();
  updateInspectorVisibility();
  const iframe = $('#previewFrame');
  iframe.removeAttribute('srcdoc');
  iframe.onload = async () => {
    await applyBrandToIframe(false);
    applyZoneAndScrimToIframe();
    applyHeroImageToIframe();
    buildDynamicSlotsPanel();
    enableCanvasInlineEditing();
    const meta = getActiveTemplateMeta();
    const isMotion = meta ? Boolean(meta.is_motion) : state.template === 'motion_showreel_master.html';
    if (isMotion) {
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
    if (typeof onReady === 'function') {
      await onReady();
    }
    fitStageToContainer();
  };
  iframe.src = getTemplateSrc();
}
