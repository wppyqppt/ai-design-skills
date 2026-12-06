/* ============================================================================
   Design Tokens Tab: 96-Var Swatch Browser + Live Brand Token Synthesizer
   - Local Mode: calls POST /api/brand/generate (full Python WCAG AA auto-tuner)
   - Static Playground Mode: pure-JS WCAG-safe neutral/primary ramp synthesizer
   ============================================================================ */

import { $, $$, getBrandTokens, hexToRgb, hslToRgb, rgbToHex, rgbToHsl, showToast, state } from './state.js';
import { applyBrandToIframe } from './stage.js';

let _switchTab = null;
export function registerTokensTabSwitcher(fn) {
  _switchTab = fn;
}

export function synthesizeTokensClientSide(anchorHex, mode, name) {
  const [h, s] = rgbToHsl(hexToRgb(anchorHex));
  const isDark = mode !== 'light';
  const neutralS = Math.min(0.18, Math.max(0.06, s * 0.25));
  const neutralL = {
    50: 0.98, 100: 0.95, 200: 0.89, 300: 0.79, 400: 0.64,
    500: 0.48, 600: 0.36, 700: 0.26, 800: 0.17, 900: 0.10, 950: 0.055,
  };
  const primaryL = {
    100: 0.93, 200: 0.84, 300: 0.72, 400: 0.60, 500: 0.50,
    600: 0.41, 700: 0.33, 800: 0.25, 900: 0.17,
  };
  const vars = {};
  Object.entries(neutralL).forEach(([k, l]) => {
    vars[`--neutral-${k}`] = rgbToHex(hslToRgb(h, neutralS, l));
  });
  Object.entries(primaryL).forEach(([k, l]) => {
    const stepShift = (Number(k) - 500) * 0.015;
    vars[`--primary-${k}`] = rgbToHex(hslToRgb(h + stepShift, Math.max(0.45, s), l));
  });

  const accentPrimary = isDark ? vars['--primary-300'] : vars['--primary-600'];
  const accentSecondary = rgbToHex(hslToRgb(h + 34, Math.max(0.55, s), isDark ? 0.72 : 0.44));
  const [ar, ag, ab] = hexToRgb(accentPrimary);

  Object.assign(vars, {
    '--bg-canvas': isDark ? vars['--neutral-950'] : vars['--neutral-50'],
    '--bg-surface': isDark ? vars['--neutral-900'] : '#FFFFFF',
    '--bg-elevated': isDark ? vars['--neutral-800'] : vars['--neutral-100'],
    '--bg-glass': isDark ? `rgba(${hexToRgb(vars['--neutral-900']).join(', ')}, 0.76)` : 'rgba(255, 255, 255, 0.82)',
    '--bg-glass-strong': isDark ? `rgba(${hexToRgb(vars['--neutral-950']).join(', ')}, 0.88)` : 'rgba(255, 255, 255, 0.94)',
    '--border-subtle': isDark ? 'rgba(148, 163, 184, 0.16)' : 'rgba(15, 23, 42, 0.12)',
    '--border-strong': `rgba(${ar}, ${ag}, ${ab}, 0.42)`,
    '--text-primary': isDark ? '#F8FAFC' : '#0F172A',
    '--text-secondary': isDark ? '#CBD5E1' : '#334155',
    '--text-muted': isDark ? '#94A3B8' : '#475569',
    '--text-on-accent': isDark ? '#030712' : '#FFFFFF',
    '--accent-primary': accentPrimary,
    '--accent-secondary': accentSecondary,
    '--accent-tertiary': rgbToHex(hslToRgb(h - 32, Math.max(0.5, s), isDark ? 0.68 : 0.40)),
    '--accent-soft': `rgba(${ar}, ${ag}, ${ab}, 0.15)`,
    '--scrim-left': isDark
      ? `linear-gradient(90deg, rgba(${hexToRgb(vars['--neutral-950']).join(', ')}, 0.94) 0%, rgba(${hexToRgb(vars['--neutral-950']).join(', ')}, 0.78) 44%, rgba(${hexToRgb(vars['--neutral-950']).join(', ')}, 0.18) 100%)`
      : 'linear-gradient(90deg, rgba(255,255,255,0.95) 0%, rgba(255,255,255,0.82) 45%, rgba(255,255,255,0.16) 100%)',
    '--elevation-1': '0 2px 6px rgba(2, 6, 23, 0.20)',
    '--elevation-2': '0 6px 14px rgba(2, 6, 23, 0.28)',
    '--elevation-3': '0 12px 26px rgba(2, 6, 23, 0.36)',
    '--elevation-4': '0 18px 40px rgba(2, 6, 23, 0.44)',
    '--elevation-5': '0 28px 60px rgba(2, 6, 23, 0.56)',
  });

  return { name, mode, css_variables: vars };
}

export async function renderTokenViewer(brandId) {
  state.tokenViewerBrand = brandId;
  $$('#tokenViewBrandBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.brand === brandId));
  const tokens = await getBrandTokens(brandId);
  const vars = tokens.css_variables || {};

  const makeRamp = (prefix, containerSel) => {
    const entries = Object.entries(vars).filter(([k]) => k.startsWith(prefix));
    const host = $(containerSel);
    if (!host) return;
    host.innerHTML = entries
      .map(
        ([k, v]) => `
      <div class="ramp-tile" data-copy="${k}: ${v};">
        <div class="ramp-swatch" style="background:${v};"></div>
        <div class="ramp-info">
          <div class="ramp-name">${k.replace('--', '')}</div>
          <div class="ramp-hex">${v}</div>
        </div>
      </div>
    `
      )
      .join('');
  };

  makeRamp('--neutral-', '#neutralRampGrid');
  makeRamp('--primary-', '#primaryRampGrid');

  const elevHost = $('#elevationGrid');
  if (elevHost) {
    const elevEntries = [1, 2, 3, 4, 5].map((lvl) => [`--elevation-${lvl}`, vars[`--elevation-${lvl}`]]);
    elevHost.innerHTML = elevEntries
      .map(
        ([k, v]) => `
      <div class="elev-demo" style="background:${vars['--bg-surface']};color:${vars['--text-primary']};box-shadow:${v};border:1px solid ${vars['--border-subtle']};">
        ${k}
      </div>
    `
      )
      .join('');
  }

  $$('.ramp-tile').forEach((tile) => {
    tile.onclick = () => {
      navigator.clipboard?.writeText(tile.dataset.copy);
      showToast(`已复制 ${tile.dataset.copy}`);
    };
  });
}

export async function handleSynthesizeBrand(applyToCanvas = false) {
  const hex = ($('#synthBrandHex')?.value || '#0D9488').trim();
  const mode = $('#synthBrandMode')?.value || 'dark';
  const name = ($('#synthBrandName')?.value || 'custom_brand').trim() || 'custom_brand';
  const btn = $('#synthBrandBtn');
  if (btn) btn.disabled = true;

  try {
    let generated = null;
    let sourceLabel = '浏览器端实时合成';
    if (state.isLocalStudio) {
      const resp = await fetch('/api/brand/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, hex, mode }),
      });
      if (resp.ok) {
        const data = await resp.json();
        generated = data.tokens;
        sourceLabel = `本地 WCAG 引擎 (${data.css_variable_count} 变量 PASS)`;
      }
    }
    if (!generated) {
      generated = synthesizeTokensClientSide(hex, mode, name);
    }

    state.customBrandTokens = generated;
    state.brandsCache['__custom__'] = generated;

    const customTabBtn = $('#tokenCustomBtn');
    if (customTabBtn) {
      customTabBtn.style.display = 'inline-flex';
      customTabBtn.textContent = `${name} (${mode})`;
    }
    await renderTokenViewer('__custom__');

    if (applyToCanvas) {
      state.brand = '__custom__';
      state.accentOverride = null;
      $$('#brandCards .brand-btn').forEach((b) => b.classList.remove('active'));
      const synthesizedAccent = (generated?.css_variables?.['--accent-primary'] || hex).toUpperCase();
      if ($('#accentOverride')) $('#accentOverride').value = synthesizedAccent;
      if ($('#accentHexLabel')) $('#accentHexLabel').textContent = synthesizedAccent;
      if (_switchTab) _switchTab('studio');
      await applyBrandToIframe(true);
      showToast(`🎨 已合成并热应用「${name}」品牌到当前画布（${sourceLabel}）`);
    } else {
      showToast(`🎨 品牌「${name}」合成完成（${sourceLabel}）`);
    }
  } catch (err) {
    showToast(`品牌合成失败：${err.message}`);
  } finally {
    if (btn) btn.disabled = false;
  }
}
