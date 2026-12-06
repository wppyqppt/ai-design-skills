/* ============================================================================
   AI Design Copilot Bar (v2.1)
   - One-sentence natural language -> Template Routing + WCAG 96-Var Brand
     Synthesis + Dynamic [data-slot] Copy Population + Optional Auto-Fix
   - Dual-Mode: Local `POST /api/copilot` (Smart Local / Gemini / OpenAI / Ollama)
     AND Static GitHub Pages client-side fallback (zero API key required!)
   ============================================================================ */

import { $, $$, pushSnapshot, showToast, state } from './state.js';
import {
  applyBrandToIframe,
  applySlotsPatchToIframe,
  loadTemplateIntoStage,
  readCurrentSlotsMap,
  serializeCurrentIframeHtml,
} from './stage.js';
import { handleAutoFix } from './audit_panel.js';
import { synthesizeTokensClientSide } from './tokens_panel.js';

const STORAGE_KEY = 'ads_copilot_cfg_v21';

function loadConfig() {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch (_) {}
  return {
    provider: 'auto',
    api_key: '',
    base_url: '',
    model: '',
    auto_fix: true,
  };
}

function saveConfig(cfg) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(cfg));
  } catch (_) {}
}

function syncConfigToForm() {
  const cfg = loadConfig();
  if ($('#copilotProvider')) $('#copilotProvider').value = cfg.provider || 'auto';
  if ($('#copilotApiKey')) $('#copilotApiKey').value = cfg.api_key || '';
  if ($('#copilotBaseUrl')) $('#copilotBaseUrl').value = cfg.base_url || '';
  if ($('#copilotModel')) $('#copilotModel').value = cfg.model || '';
  if ($('#copilotAutoFixToggle')) $('#copilotAutoFixToggle').checked = cfg.auto_fix !== false;
  updateProviderBadge(cfg);
}

function readConfigFromForm() {
  const cfg = {
    provider: $('#copilotProvider')?.value || 'auto',
    api_key: ($('#copilotApiKey')?.value || '').trim(),
    base_url: ($('#copilotBaseUrl')?.value || '').trim(),
    model: ($('#copilotModel')?.value || '').trim(),
    auto_fix: Boolean($('#copilotAutoFixToggle')?.checked),
  };
  saveConfig(cfg);
  updateProviderBadge(cfg);
  return cfg;
}

function updateProviderBadge(cfg) {
  const pill = $('#copilotEnginePill');
  if (!pill) return;
  const p = cfg.provider || 'auto';
  if (p === 'smart-local' || (p === 'auto' && !cfg.api_key)) {
    pill.textContent = 'Smart Local';
  } else {
    pill.textContent = p.toUpperCase();
  }
}

/* ---------- Pure Client-Side Fallback for Static GitHub Pages ---------- */
function runClientSideCopilot(prompt) {
  const low = prompt.toLowerCase();
  const moodTable = [
    [['祖母绿', '深绿', '翡翠', 'emerald', 'teal'], '#0D9488', 'dark', 'emerald_copilot'],
    [['赛博紫', '深紫', '紫罗兰', 'purple', 'violet'], '#7C3AED', 'dark', 'violet_copilot'],
    [['米白', '纸感', '浅色', '极简白', 'editorial', 'light'], '#A62E0F', 'light', 'editorial_copilot'],
    [['珊瑚', '橙红', '暖橙', 'coral', 'orange'], '#F97316', 'dark', 'coral_copilot'],
    [['黑金', '琥珀', '金', 'gold', 'amber'], '#D97706', 'dark', 'amber_copilot'],
    [['科技蓝', '深海', '蓝', 'blue', 'ocean'], '#0EA5E9', 'dark', 'ocean_copilot'],
  ];
  const hexM = prompt.match(/#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b/);
  let hex = hexM ? hexM[0].toUpperCase() : null;
  let mode = low.includes('浅色') || low.includes('白底') || low.includes('米白') || low.includes('light') ? 'light' : null;
  let bName = 'copilot_brand';
  for (const [kws, hx, md, nm] of moodTable) {
    if (kws.some((k) => low.includes(k))) {
      hex = hex || hx;
      mode = mode || md;
      bName = nm;
      break;
    }
  }

  const tplHints = [
    [['定价', '套餐', '价格', 'pricing'], 'pricing_comparison_grid.html'],
    [['架构', '拓扑', 'architecture', 'diagram'], 'architecture_diagram_master.html'],
    [['数据', '图表', '趋势', 'chart', 'kpi'], 'data_chart_infographic.html'],
    [['小红书', '套图', '滑动', 'carousel'], 'social_carousel_master.html'],
    [['更新日志', '版本', 'changelog'], 'changelog_infographic.html'],
    [['命令行', 'cli', '终端', 'developer'], 'developer_cli_launch.html'],
    [['路线图', '时间轴', 'roadmap'], 'timeline_roadmap_master.html'],
    [['演讲', '大会', '海报', 'speaker'], 'speaker_event_poster.html'],
    [['电商', '商品', '产品卡', 'ecommerce'], 'ecommerce_product_card.html'],
    [['金句', '语录', 'quote'], 'quote_editorial_card.html'],
    [['og', '分享卡', '封面卡'], 'og_card_master.html'],
    [['ppt', '演示', '幻灯片', 'deck'], 'slide_deck_master.html'],
    [['bento', '看板'], 'ui_bento_showcase.html'],
  ];

  let targetFile = state.template;
  if (!low.includes('当前页') && !low.includes('当前画布')) {
    for (const [kws, fname] of tplHints) {
      if (kws.some((k) => low.includes(k)) && state.templatesRegistry.some((t) => (t.filename || t.file) === fname)) {
        targetFile = fname;
        break;
      }
    }
  }

  const isStyleOnly =
    (low.includes('当前页') || low.includes('当前画布')) &&
    (low.includes('主题') || low.includes('配色') || low.includes('主色') || low.includes('风格')) &&
    !low.includes('文案') &&
    !low.includes('标题');

  const meta = state.templatesRegistry.find((t) => (t.filename || t.file) === targetFile) || {};
  const topic = prompt
    .replace(/^(请|帮我|给我|我想|想要)+/i, '')
    .replace(/^(做一张|做一个|做一套|生成一张|设计一张|把当前页改成)\s*/i, '')
    .split(/[，,。!！]/)[0]
    .replace(/(的)?(三档|3档|3\s*档|定价页|架构图|数据看板|小红书|海报|风格|主题|配色).*$/i, '')
    .trim() || prompt.slice(0, 20);

  const brand_tokens = hex ? synthesizeTokensClientSide(hex, mode || 'dark', bName) : null;
  return {
    status: 'PASS',
    engine: 'Smart Local (静态游乐场)',
    template: targetFile,
    template_meta: {
      file: targetFile,
      title: meta.title || targetFile,
      width: meta.default_width || meta.width || 1920,
      height: meta.default_height || meta.height || 1080,
      ratio: meta.ratio_label || meta.ratio || '16:9',
    },
    brand_id: brand_tokens ? '__custom__' : state.brand,
    brand_hex: hex,
    brand_mode: mode,
    brand_tokens,
    slots: isStyleOnly
      ? {}
      : {
          eyebrow: `${topic.toUpperCase().slice(0, 24)} // STUDIO EDITION`,
          headline: `${topic} · 下一代智能视觉方案`,
          subtitle: `围绕「${prompt.slice(0, 56)}」自动装配，兼顾高对比度与专业层级。`,
          subheadline: `围绕「${prompt.slice(0, 56)}」自动装配，兼顾高对比度与专业层级。`,
          cta: `立即体验 ${topic.slice(0, 10)}`,
        },
    rationale: isStyleOnly ? `已为当前画布切换配色主题（保留原有文案）。` : `已匹配母版 ${meta.title || targetFile} 并自动合成配色与文案。`,
  };
}

export async function runCopilotPrompt(customPrompt = null) {
  const input = $('#copilotPromptInput');
  const prompt = (customPrompt !== null ? customPrompt : input?.value || '').trim();
  if (!prompt) {
    showToast('请输入一句话设计需求，或点击下方快捷示例');
    input?.focus();
    return;
  }
  if (input && customPrompt !== null) input.value = customPrompt;

  const cfg = readConfigFromForm();
  const btn = $('#copilotSendBtn');
  if (btn) {
    btn.disabled = true;
    btn.textContent = '⏳ 导演装配中...';
  }

  try {
    let data = null;
    if (state.isLocalStudio) {
      const resp = await fetch('/api/copilot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt,
          current_template: state.template,
          current_slots: readCurrentSlotsMap(),
          provider: cfg.provider,
          api_key: cfg.api_key || null,
          base_url: cfg.base_url || null,
          model: cfg.model || null,
        }),
      });
      data = await resp.json();
      if (!resp.ok) throw new Error(data.error || 'Copilot 请求失败');
    } else {
      data = runClientSideCopilot(prompt);
    }

    // Apply synthesized brand tokens if returned
    if (data.brand_tokens) {
      state.customBrandTokens = data.brand_tokens;
      state.brandsCache['__custom__'] = data.brand_tokens;
      state.brand = data.brand_id || '__custom__';
      state.accentOverride = null;
      $$('#brandCards .brand-btn').forEach((b) => b.classList.toggle('active', b.dataset.brand === state.brand));
      const acc = (data.brand_tokens.css_variables?.['--accent-primary'] || data.brand_hex || '#38BDF8').toUpperCase();
      if ($('#accentOverride')) $('#accentOverride').value = acc;
      if ($('#accentHexLabel')) $('#accentHexLabel').textContent = acc;
    }

    const targetTpl = data.template;
    const isSameTemplate = targetTpl === state.template;
    const afterApply = async () => {
      const patched = applySlotsPatchToIframe(data.slots || {});
      const note = `✨ [${data.engine}] ${data.rationale || `已装配 ${targetTpl}`}（更新 ${patched} 处槽位）`;
      showToast(note);
      if (cfg.auto_fix) {
        await handleAutoFix();
      }
    };

    if (isSameTemplate) {
      pushSnapshot(serializeCurrentIframeHtml());
      await applyBrandToIframe(false);
      await afterApply();
    } else {
      state.template = targetTpl;
      state.slideIndex = '1';
      state.selectedHeroUri = null;
      const meta =
        state.templatesRegistry.find((t) => (t.filename || t.file) === targetTpl) || data.template_meta || {};
      state.activeTemplateMeta = meta;
      state.width = Number(meta.default_width || meta.width || 1920);
      state.height = Number(meta.default_height || meta.height || 1080);
      state.ratioLabel = meta.ratio_label || meta.ratio || `${state.width}x${state.height}`;
      $$('#templateList .tpl-btn').forEach((b) => b.classList.toggle('active', b.dataset.tpl === targetTpl));
      $$('#ratioBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.label === state.ratioLabel));
      loadTemplateIntoStage(afterApply);
    }
  } catch (err) {
    showToast(`AI 副驾驶失败：${err.message}`);
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = '✨ 一键改图';
    }
  }
}

export function wireCopilotBar() {
  syncConfigToForm();

  $('#copilotSendBtn')?.addEventListener('click', () => runCopilotPrompt());
  $('#copilotPromptInput')?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      runCopilotPrompt();
    }
  });

  $$('#copilotQuickChips .copilot-chip').forEach((chip) => {
    chip.onclick = () => runCopilotPrompt(chip.dataset.prompt || '');
  });

  const popover = $('#copilotSettingsPopover');
  $('#copilotSettingsBtn')?.addEventListener('click', (e) => {
    e.stopPropagation();
    if (!popover) return;
    popover.classList.toggle('open');
  });
  $('#copilotSaveCfgBtn')?.addEventListener('click', () => {
    readConfigFromForm();
    popover?.classList.remove('open');
    showToast('已保存 AI 副驾驶模型设置（仅保存在当前会话内存）');
  });
  document.addEventListener('click', (e) => {
    if (popover?.classList.contains('open') && !popover.contains(e.target) && e.target !== $('#copilotSettingsBtn')) {
      popover.classList.remove('open');
    }
  });
}
