/* ============================================================================
   Asset-Driven Designer Web Studio v2.0 — Main Entrypoint (Zero-Build ES Modules)
   ============================================================================ */

import { $, $$, detectBackend, getBrandTokens, showToast, state } from './state.js';
import {
  applyBrandToIframe,
  applyZoneAndScrimToIframe,
  fitStageToContainer,
  getActiveTemplateMeta,
  loadTemplateIntoStage,
  performRedo,
  performUndo,
  setZoomMode,
  stepZoom,
  toggleSafeGuides,
} from './stage.js';
import { handleAutoFix, handleDownloadHtml, handleExport, handleRunAudit, renderAuditPanel } from './audit_panel.js';
import { applySrtSync, handleSynthesizeVoice, registerMotionAuditRenderer, seekMotion, stopMotionPlayback, toggleMotionPlayback } from './motion_panel.js';
import { handleAssetUpload, loadAssetsCatalog, registerAssetsTabSwitcher } from './assets_vault.js';
import { handleSynthesizeBrand, registerTokensTabSwitcher, renderTokenViewer } from './tokens_panel.js';
import { wireCopilotBar } from './copilot_bar.js';
import { initDeckBuilder } from './deck_builder.js';
import { initLaunchKitPanel, registerLaunchKitTabSwitcher } from './launch_kit_panel.js';
import { initWechatPanel, registerWechatTabSwitcher } from './wechat_panel.js';

export function switchTab(tabId) {
  $$('.nav-tab').forEach((b) => b.classList.toggle('active', b.dataset.tab === tabId));
  $$('.view-pane').forEach((p) => p.classList.toggle('active', p.id === `pane-${tabId}`));
  if (tabId === 'studio') setTimeout(fitStageToContainer, 30);
  if (tabId === 'launchkit') initLaunchKitPanel();
  if (tabId === 'wechat') initWechatPanel();
  if (tabId === 'deck') initDeckBuilder();
  if (tabId === 'assets') loadAssetsCatalog();
  if (tabId === 'tokens') renderTokenViewer(state.tokenViewerBrand);
}

registerMotionAuditRenderer(renderAuditPanel);
registerAssetsTabSwitcher(switchTab);
registerTokensTabSwitcher(switchTab);
registerLaunchKitTabSwitcher(switchTab);
registerWechatTabSwitcher(switchTab);

/* ---------- Template Manifest / Registry Hydration & Filtering ---------- */
function bindTemplateButtons() {
  $$('#templateList .tpl-btn').forEach((btn) => {
    btn.onclick = () => {
      $$('#templateList .tpl-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.template = btn.dataset.tpl;
      state.activeTemplateMeta =
        state.templatesRegistry.find((t) => t.filename === state.template || t.file === state.template) || null;
      state.selectedHeroUri = null;
      state.slideIndex = '1';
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

function renderTemplateList() {
  const host = $('#templateList');
  if (!host) return;
  const total = state.templatesRegistry.length;
  const q = (state.templateSearch || '').trim().toLowerCase();
  const cat = state.templateFilterCat || 'all';

  const filtered = state.templatesRegistry.filter((t) => {
    if (cat !== 'all' && (t.category || '').toLowerCase() !== cat) return false;
    if (!q) return true;
    const hay = [
      t.id,
      t.filename,
      t.title,
      t.subtitle,
      t.category,
      t.ratio_label,
      ...(t.tags || []),
      ...(t.style_anchors || []),
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase();
    return q.split(/\s+/).every((tok) => hay.includes(tok));
  });

  if ($('#templateCountBadge')) {
    $('#templateCountBadge').textContent =
      filtered.length === total ? `${total} 套` : `${filtered.length} / ${total} 套`;
  }

  if (!filtered.length) {
    host.innerHTML = `<div class="tpl-empty">未找到匹配模板，请尝试其他关键词或切换分类。</div>`;
    return;
  }

  host.innerHTML = filtered
    .map((t) => {
      const file = t.filename || t.file;
      const w = t.default_width || t.width || 1920;
      const h = t.default_height || t.height || 1080;
      const ratio = t.ratio_label || t.ratio || '16:9';
      return `
      <button class="tpl-btn ${file === state.template ? 'active' : ''}" data-tpl="${file}" data-w="${w}" data-h="${h}" data-ratio="${ratio}">
        <img class="tpl-preview" loading="lazy" alt="" src="./showcase/thumbs/${t.id}.png">
        <div class="tpl-summary">
          <div class="tpl-title">${t.title}</div>
          <div class="tpl-sub">${t.subtitle || ''}</div>
        </div>
        <span class="tpl-tag">${t.tag || ratio}</span>
      </button>`;
    })
    .join('');
  bindTemplateButtons();
}

async function hydrateTemplatesFromManifest() {
  const sources = ['./templates_registry.json', state.isLocalStudio ? '/api/templates' : './templates/manifest.json'];
  for (const url of sources) {
    try {
      const resp = await fetch(url, { cache: 'no-store' });
      if (!resp.ok) continue;
      const data = await resp.json();
      const rawList = data.templates || [];
      if (!rawList.length) continue;
      state.templatesRegistry = rawList.map((t) => ({
        ...t,
        filename: t.filename || t.file,
        default_width: t.default_width || t.width || 1920,
        default_height: t.default_height || t.height || 1080,
        ratio_label: t.ratio_label || t.ratio || '16:9',
        category: t.semantic_category || t.category || (t.supports_motion ? 'motion' : 'poster'),
        is_motion: typeof t.is_motion === 'boolean' ? t.is_motion : Boolean(t.supports_motion),
        supports_slides: typeof t.supports_slides === 'boolean' ? t.supports_slides : Array.isArray(t.slides) && t.slides.length > 1,
        slide_count: t.slide_count || (Array.isArray(t.slides) ? t.slides.length : 1),
        supports_safe_zone: typeof t.supports_safe_zone === 'boolean' ? t.supports_safe_zone : false,
      }));
      if (!state.templatesRegistry.some((t) => t.filename === state.template)) {
        state.template = state.templatesRegistry[0].filename;
      }
      state.activeTemplateMeta =
        state.templatesRegistry.find((t) => t.filename === state.template) || state.templatesRegistry[0];
      renderTemplateList();
      return;
    } catch (_) {}
  }
}

/* ---------- Event Wiring & Keyboard Shortcuts ---------- */
function wireEvents() {
  $$('.nav-tab').forEach((btn) => {
    btn.onclick = () => switchTab(btn.dataset.tab);
  });

  if ($('#templateSearchInput')) {
    $('#templateSearchInput').oninput = (e) => {
      state.templateSearch = e.target.value;
      renderTemplateList();
    };
  }
  $$('#templateCategoryChips .tpl-cat-chip').forEach((chip) => {
    chip.onclick = () => {
      $$('#templateCategoryChips .tpl-cat-chip').forEach((c) => c.classList.remove('active'));
      chip.classList.add('active');
      state.templateFilterCat = chip.dataset.cat || 'all';
      renderTemplateList();
    };
  });

  // Brand switcher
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
      await applyBrandToIframe(true);
    };
  });

  $('#accentOverride').oninput = async (e) => {
    state.accentOverride = e.target.value.toUpperCase();
    $('#accentHexLabel').textContent = state.accentOverride;
    await applyBrandToIframe(false);
  };

  $('#resetBrandBtn').onclick = async () => {
    state.accentOverride = null;
    if (state.brand === '__custom__') state.brand = 'default_tech';
    const t = await getBrandTokens(state.brand);
    const acc = t.css_variables['--accent-primary'] || '#38BDF8';
    $('#accentOverride').value = acc;
    $('#accentHexLabel').textContent = acc;
    await applyBrandToIframe(true);
    showToast('已恢复默认 Brand Token');
  };

  // Ratio & Safe Zone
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
    const [z, s] = e.target.value.split('|');
    state.zoneClass = `zone-${z}`;
    state.scrimClass = s;
    applyZoneAndScrimToIframe();
  };

  // Stage toolbar: Sidebar collapse, Guides, Zoom, Undo/Redo, Audit, Auto-Fix, Exports
  if ($('#toggleSidebarBtn')) {
    $('#toggleSidebarBtn').onclick = () => {
      const layout = $('.studio-layout');
      const collapsed = layout.classList.toggle('is-sidebar-collapsed');
      $('#toggleSidebarBtn').classList.toggle('is-active', collapsed);
      setTimeout(fitStageToContainer, 180);
    };
  }
  if ($('#toggleDrawerBtn')) {
    $('#toggleDrawerBtn').onclick = () => {
      const drawer = $('.audit-drawer');
      const collapsed = drawer.classList.toggle('is-collapsed');
      $('#toggleDrawerBtn').textContent = collapsed ? '▴ 展开' : '▾ 收起';
      setTimeout(fitStageToContainer, 180);
    };
  }
  if ($('#toggleGuidesBtn')) $('#toggleGuidesBtn').onclick = toggleSafeGuides;
  if ($('#undoBtn')) $('#undoBtn').onclick = performUndo;
  if ($('#redoBtn')) $('#redoBtn').onclick = performRedo;

  $$('#zoomControls .zoom-btn').forEach((btn) => {
    btn.onclick = () => {
      const z = btn.dataset.zoom;
      if (z === 'in') stepZoom(0.15);
      else if (z === 'out') stepZoom(-0.15);
      else setZoomMode(z === 'fit' ? 'fit' : Number(z));
    };
  });

  $('#runAuditBtn').onclick = handleRunAudit;
  if ($('#autoFixBtn')) $('#autoFixBtn').onclick = handleAutoFix;
  $('#downloadHtmlBtn').onclick = handleDownloadHtml;
  $('#exportPrimaryBtn').onclick = () => {
    const isMotion = getActiveTemplateMeta()?.is_motion || state.template === 'motion_showreel_master.html';
    handleExport(isMotion ? 'mp4' : 'png', switchTab);
  };
  $('#exportSecondaryBtn').onclick = () => {
    const isMotion = getActiveTemplateMeta()?.is_motion || state.template === 'motion_showreel_master.html';
    handleExport(isMotion ? 'gif' : 'pdf', switchTab);
  };
  if ($('#exportPptxBtn')) {
    $('#exportPptxBtn').onclick = () => handleExport('pptx', switchTab);
  }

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
  if ($('#applySrtBtn')) $('#applySrtBtn').onclick = applySrtSync;
  if ($('#synthVoiceBtn')) $('#synthVoiceBtn').onclick = handleSynthesizeVoice;

  // Asset vault controls
  ['#assetSearchInput', '#assetTypeFilter', '#assetBriFilter', '#assetZoneFilter', '#assetColorFilter', '#useColorSort'].forEach((sel) => {
    if ($(sel)) {
      $(sel).oninput = loadAssetsCatalog;
      $(sel).onchange = loadAssetsCatalog;
    }
  });
  $('#refreshAssetsBtn').onclick = loadAssetsCatalog;
  $('#uploadAssetBtn').onclick = () => {
    if (!state.isLocalStudio) {
      showToast('上传入库需先在本地运行 ads studio');
      switchTab('docs');
      return;
    }
    $('#assetUploadInput').click();
  };
  $('#assetUploadInput').onchange = (e) => {
    if (e.target.files?.[0]) handleAssetUpload(e.target.files[0]);
    e.target.value = '';
  };

  // Tokens viewer & live Brand Synthesizer
  $$('#tokenViewBrandBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => renderTokenViewer(btn.dataset.brand);
  });
  if ($('#synthBrandBtn')) $('#synthBrandBtn').onclick = () => handleSynthesizeBrand(false);
  if ($('#synthApplyBtn')) $('#synthApplyBtn').onclick = () => handleSynthesizeBrand(true);
  if ($('#synthBrandHex')) {
    $('#synthBrandHex').oninput = (e) => {
      if ($('#synthHexReadout')) $('#synthHexReadout').textContent = e.target.value.toUpperCase();
    };
  }

  // Copy buttons
  $$('[data-copy-target]').forEach((btn) => {
    btn.onclick = () => {
      const txt = document.getElementById(btn.dataset.copyTarget)?.textContent || '';
      navigator.clipboard?.writeText(txt);
      showToast('已复制到剪贴板');
    };
  });

  // Global keyboard shortcuts (when not typing inside input/textarea)
  window.addEventListener('keydown', (e) => {
    const tag = (document.activeElement?.tagName || '').toLowerCase();
    const isTyping = tag === 'input' || tag === 'textarea' || document.activeElement?.isContentEditable;
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z' && !isTyping) {
      e.preventDefault();
      if (e.shiftKey) performRedo();
      else performUndo();
    } else if (!isTyping && e.key === ' ' && getActiveTemplateMeta()?.is_motion) {
      e.preventDefault();
      toggleMotionPlayback();
    } else if (!isTyping && e.key.toLowerCase() === 'g' && !e.metaKey && !e.ctrlKey) {
      toggleSafeGuides();
    }
  });

  let _roRaf = null;
  new ResizeObserver(() => {
    if (_roRaf) cancelAnimationFrame(_roRaf);
    _roRaf = requestAnimationFrame(fitStageToContainer);
  }).observe($('#stageWrap'));
}

/* ---------- Boot ---------- */
(async function boot() {
  wireEvents();
  wireCopilotBar();
  await detectBackend();
  await hydrateTemplatesFromManifest();
  const id = new URLSearchParams(location.search).get('template');
  const requested = state.templatesRegistry.find(t => t.id === id);
  const button = requested && Array.from($$('#templateList .tpl-btn')).find(b => b.dataset.tpl === requested.filename);
  if (button) {
    button.click();
    $('#templateList').scrollTop = button.offsetTop - $('#templateList').offsetTop;
  }
  else loadTemplateIntoStage();
})();
