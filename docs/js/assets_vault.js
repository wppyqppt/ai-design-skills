/* ============================================================================
   Asset Vault Tab: SQLite / Manifest Query, CIE Lab ΔE Ranking,
   3×3 Edge-Variance Safe-Zone Heatmap, Upload & Apply-to-Canvas
   ============================================================================ */

import { $, $$, deltaELab, detectBackend, showToast, state } from './state.js';
import { loadTemplateIntoStage } from './stage.js';

let _switchTab = null;
export function registerAssetsTabSwitcher(fn) {
  _switchTab = fn;
}

function buildHeatmapHtml(grid) {
  if (!Array.isArray(grid) || grid.length !== 3) return '';
  const flat = grid.flat();
  const maxV = Math.max(...flat, 1);
  return flat
    .map((v) => {
      const norm = v / maxV;
      const bg =
        norm < 0.25
          ? 'rgba(16, 185, 129, 0.42)'
          : norm < 0.6
            ? 'rgba(245, 158, 11, 0.42)'
            : 'rgba(239, 68, 68, 0.48)';
      return `<div class="hm-cell" style="background:${bg};">${v.toFixed(1)}</div>`;
    })
    .join('');
}

export function renderAssetCards(assets) {
  const grid = $('#assetGrid');
  if (!grid) return;
  if (!assets.length) {
    grid.innerHTML = `<div style="color:var(--text-muted);padding:32px;">未找到符合条件的素材，请放宽筛选条件。</div>`;
    return;
  }
  grid.innerHTML = assets
    .map((a) => {
      const isSvg = a.format === 'svg';
      const thumbSrc = a.preview_url || `./${a.uri}`;
      const swatches = (a.dominant_hex_list || [])
        .map((hx) => `<span class="hex-chip"><i style="background:${hx};"></i>${hx}</span>`)
        .join('');
      const hmHtml = buildHeatmapHtml(a.grid_3x3_edge_variance);
      const deBadge =
        a._minDe !== null && a._minDe !== undefined
          ? ` · ΔE ${a._minDe}`
          : a.score_breakdown?.min_delta_e !== undefined
            ? ` · ΔE ${a.score_breakdown.min_delta_e}`
            : '';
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
    })
    .join('');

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
      const normalizeZone = {
        'left-column': ['left-column', 'scrim-left'],
        'right-column': ['right-column', 'scrim-right'],
        'top-half': ['top-half', 'scrim-top'],
        'top-bar': ['top-half', 'scrim-top'],
        'bottom-bar': ['bottom-bar', 'scrim-bottom'],
        'bottom-half': ['bottom-bar', 'scrim-bottom'],
        center: ['center', 'scrim-radial'],
      };
      const [normZone, normScrim] = normalizeZone[zone] || ['left-column', 'scrim-left'];
      state.zoneClass = `zone-${normZone}`;
      state.scrimClass = normScrim;

      const zoneSel = $('#zoneSelect');
      if (zoneSel) zoneSel.value = `${normZone}|${normScrim}`;

      if (bri > 62) state.brand = 'editorial_minimal';
      else if (bri < 35) state.brand = 'default_tech';
      $$('#brandCards .brand-btn').forEach((b) => b.classList.toggle('active', b.dataset.brand === state.brand));

      // Auto-switch to Hero Composite poster if active template lacks a full-bleed hero image slot
      const heroCapable = new Set(['poster_hero_composite.html', 'slide_deck_master.html']);
      let switchedNote = '';
      if (!heroCapable.has(state.template)) {
        state.template = 'poster_hero_composite.html';
        state.width = 1920;
        state.height = 1080;
        state.ratioLabel = '16:9';
        state.slideIndex = '1';
        $$('#templateList .tpl-btn').forEach((b) => b.classList.toggle('active', b.dataset.tpl === state.template));
        $$('#ratioBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.label === '16:9'));
        switchedNote = '（已自动切换至 Hero Composite 海报）';
      }

      if (_switchTab) _switchTab('studio');
      loadTemplateIntoStage();
      showToast(`已载入底图并自动对齐安全区 ${normZone}${switchedNote}`);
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

export async function loadAssetsCatalog() {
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
    list = list.filter((a) =>
      briF === 'dark' ? a.brightness_score < 45 : briF === 'light' ? a.brightness_score > 60 : a.brightness_score >= 45 && a.brightness_score <= 60
    );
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

export async function handleAssetUpload(file) {
  if (!state.isLocalStudio) {
    showToast('上传入库需在本地运行 ads studio');
    if (_switchTab) _switchTab('docs');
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
