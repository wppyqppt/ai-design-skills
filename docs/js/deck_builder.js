/* ============================================================================
   Asset-Driven Designer v2.1 — Visual Atomic Deck Builder (Dual-Mode Zero-Build)
   - Static Playground Mode: compiles all 16 atomic blocks client-side from
     `./blocks_bundle.json`, supports live slide reordering, live slot editing,
     16:9 / 3:4 / 9:16 / 1:1 ratio switching, brand token switching, HTML/JSON
     export, and in-iframe audit.
   - Local Studio Mode (`ads studio`): unlocks server-side Playwright
     `--all-slides` audit and one-click editable multi-slide `.pptx` export via
     `POST /api/assemble`.
   ============================================================================ */

import { $, $$, getBrandTokens, showToast, state } from './state.js';

const RATIO_DIMS = {
  '16:9': { w: 1920, h: 1080, cls: 'deck-landscape' },
  '4:3': { w: 1600, h: 1200, cls: 'deck-landscape' },
  '3:4': { w: 1200, h: 1600, cls: 'deck-portrait' },
  '9:16': { w: 1080, h: 1920, cls: 'deck-portrait' },
  '1:1': { w: 1200, h: 1200, cls: 'deck-portrait' },
};

const SVG_ICONS = [
  '<path d="M12 3l1.9 5.8a2 2 0 0 0 1.3 1.3L21 12l-5.8 1.9a2 2 0 0 0-1.3 1.3L12 21l-1.9-5.8a2 2 0 0 0-1.3-1.3L3 12l5.8-1.9a2 2 0 0 0 1.3-1.3Z"/>',
  '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
  '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
  '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/>',
];

const DEFAULT_BLOCK_SLOTS = {
  cover_hero: {
    eyebrow: 'KEYNOTE · 2026',
    headline: '下一代资产驱动视觉生产引擎',
    subheadline: '16 个双画幅原子区块自由拼装，一键导出高清 PNG 与原生可编辑 PPTX。',
    hero_image: 'bg/tech_neural_dark_hero.png',
  },
  cover_swiss: {
    eyebrow: 'SWISS EDITORIAL · ISSUE 01',
    headline: '用设计系统秩序重构每一页视觉表达',
    subheadline: '告别拼凑排版，以 96 变量令牌驱动全套演示与图文卡片。',
    pills: ['96 变量令牌', 'WCAG AA 对比度', '零外链离线可用'],
  },
  cover_split: {
    eyebrow: 'PRODUCT OVERVIEW',
    headline: '让视觉设计成为可复用的工程流水线',
    subheadline: '从素材检索到自动化像素审计，全流程确定性交付。',
    hero_image: 'bg/apple_titanium_arc_16x9.png',
    cta: '立即探索 →',
  },
  content_bento_3col: {
    eyebrow: 'CORE CAPABILITIES',
    headline: '三大核心能力模块',
    items: [
      { title: '联邦素材检索', desc: '融合本地资产与 14 个开源仓库、Lobe Icons 及 Openverse CC0。', meta: '1,078+ ASSETS' },
      { title: '原子区块拼装', desc: '16 个双画幅标准区块自由组合，支持无限页数扩展。', meta: '16 BLOCKS', featured: true },
      { title: '像素级自动质检', desc: 'Playwright 实测对比度与安全边距，0 Error 阻断门禁。', meta: '0 ERRORS' },
    ],
  },
  content_comparison: {
    eyebrow: 'BEFORE VS AFTER',
    headline: '传统手工制作 vs 资产驱动引擎',
    left_tag: 'BEFORE',
    left_title: '传统手工拼贴',
    left_items: ['逐页手动调色与对齐，耗时数小时', '换品牌需全套重做，风格易漂移', '肉眼排查溢字与低对比度易漏检'],
    right_tag: 'AFTER',
    right_title: '资产驱动流水线',
    right_items: ['声明式 JSON 秒级拼装整套文稿', '96 变量一键跨品牌无损换肤', 'Playwright 像素对比度自动自愈'],
  },
  content_media_split: {
    eyebrow: 'VISUAL PROOF',
    headline: '高质感视觉与结构化叙事并重',
    hero_image: 'bg/braun_matte_dial_16x9.png',
    summary: '自动识别底图主色与 3×3 安全区，让图像与文字天然和谐。',
    bullets: ['支持 16:9 / 3:4 / 9:16 多画幅自适应', '内置 AP-19 防穿帮内描边环', '所有导出均可离线二次编辑'],
  },
  content_checklist: {
    eyebrow: '4-STEP WORKFLOW',
    headline: '四步完成生产级视觉交付',
    steps: [
      { num: '01', title: '锁定品牌令牌', desc: '选择预设或输入任意 Hex 合成 96 变量体系。' },
      { num: '02', title: '联邦检索素材', desc: '按色差与安全区自动匹配高质量底图与图标。' },
      { num: '03', title: '组合原子区块', desc: '拖拽排序封面、内容、数据与叙事模块。' },
      { num: '04', title: '质检与多端导出', desc: '全页通过严格质检并输出 PNG / PDF / PPTX。' },
    ],
  },
  data_kpi_hero: {
    eyebrow: 'KEY METRICS',
    headline: '实测效率与质量跃升',
    metrics: [
      { delta: '+10.4x', value: '12 秒', label: '6 页演示文稿拼装与质检总耗时' },
      { delta: 'WCAG AA', value: '100%', label: '3 品牌矩阵像素对比度通关率' },
      { delta: 'NATIVE PPTX', value: '86+', label: '单套文稿自动生成的原生可编辑文本框' },
    ],
    takeaway: '通过版式与内容彻底解耦，团队在保持专业级审美的同时实现了规模化复利。',
  },
  data_bar_chart: {
    eyebrow: 'BENCHMARK',
    headline: '关键体验维度实测对比',
    bars: [
      { label: '首屏视觉层级清晰度', value: '94%', pct: 94 },
      { label: '多品牌换肤复用效率', value: '91%', pct: 91 },
      { label: '跨画幅零溢出达标率', value: '98%', pct: 98 },
      { label: '可编辑 PPTX 还原度', value: '89%', pct: 89 },
    ],
  },
  data_funnel: {
    eyebrow: 'CONVERSION FUNNEL',
    headline: '内容发布全链路转化漏斗',
    stages: [
      { label: '首图曝光触达', value: '128,400', rate: '100% 基准', width_pct: 100 },
      { label: '3 秒停留点击', value: '42,370', rate: '33.0% CTR', width_pct: 84 },
      { label: '滑屏完读全部卡片', value: '24,150', rate: '57.0% 完读率', width_pct: 68 },
      { label: '收藏 / 预约转化', value: '8,690', rate: '36.0% 转化', width_pct: 54 },
    ],
  },
  data_architecture: {
    eyebrow: 'SYSTEM TOPOLOGY',
    headline: '三层架构流水线总览',
    lanes: [
      { tag: 'LAYER 01', title: '联邦检索层', nodes: ['SQLite + FTS5 索引', 'CIE Lab ΔE 色差排序', 'Lobe / Openverse 按需缓存'] },
      { tag: 'LAYER 02', title: '原子拼装层', nodes: ['96 变量令牌注入', '16 双画幅区块模板', '单文件零外链 HTML 输出'] },
      { tag: 'LAYER 03', title: '质检交付层', nodes: ['Playwright 像素审计', 'Auto-Fix 自动自愈', 'PNG / PDF / 可编辑 PPTX'] },
    ],
  },
  story_timeline: {
    eyebrow: 'ROADMAP',
    headline: '四个阶段演进里程碑',
    milestones: [
      { phase: 'Q1 · SHIPPED', title: '令牌与审计底座', desc: '建立 96 变量体系与像素对比度质检。' },
      { phase: 'Q2 · SHIPPED', title: '全网素材联邦化', desc: '接入 14 开源仓与 6 大外部设计 API。' },
      { phase: 'Q3 · ACTIVE', title: '原子拼装与副驾驶', desc: '16 区块可视化拼装与一句话改图上线。', active: true },
      { phase: 'Q4 · PLANNED', title: '百套分包与生态', desc: '开放社区专题分包与插件审计规则市场。' },
    ],
  },
  story_quote: {
    eyebrow: 'EDITORIAL QUOTE',
    quote: '好的视觉系统不是叠加华丽装饰，而是替信息建立无需解释的秩序与呼吸感。',
    context: '当字号层级、留白比例与色彩对比度都由严密令牌驱动，创作者便能专注于表达本身。',
    author: '陈予安 · Chen Yuan',
    role: 'Visual Systems Director',
  },
  story_testimonial: {
    eyebrow: 'CUSTOMER STORY',
    headline: '设计工程团队真实落地反馈',
    quote: '引入原子拼装与 3 品牌矩阵质检后，我们每周产品发布海报与路演 PPT 的制作周期从两天缩短到二十分钟。',
    customer: '林知行 · Head of Product Design',
    role: 'Nebula Cloud Inc.',
    impacts: [
      { tag: 'EFFICIENCY', value: '-85%', label: '常规发布视觉制作耗时' },
      { tag: 'QUALITY', value: '0', label: '线上发布低对比度返工' },
    ],
  },
  story_pricing: {
    eyebrow: 'PLANS & PRICING',
    headline: '按团队规模灵活选择方案',
    tiers: [
      { name: 'Starter 个人版', badge: 'MIT', price: '$0', features: ['16 套离线核心母版', '本地 SQLite 资产库', '无限 PNG / PPTX 导出'] },
      { name: 'Pro 团队版', badge: 'RECOMMENDED', price: '$49/月', featured: true, features: ['16+ 原子区块可视化拼装', 'AI 一句话副驾驶改图', 'PR 自动 3 品牌质检门禁'] },
      { name: 'Enterprise', badge: 'SLA', price: '定制', features: ['私有 DAM 联邦检索', '自定义品牌合规插件', '高并发无头渲染集群'] },
    ],
  },
  story_cta_end: {
    eyebrow: 'GET STARTED',
    headline: '立即开启你的资产驱动视觉生产线',
    subheadline: '开源免费 · 兼容 Antigravity / Claude Code / Cursor MCP 与本地 Web Studio。',
    cta: '克隆仓库立即体验 →',
    url: 'github.com/wppyqppt/ai-design-skills',
  },
};

const deckState = {
  bundle: null,
  loaded: false,
  spec: null,
  activeSlideIdx: 0,
  lastCompiledHtml: '',
};

function esc(v) {
  return String(v ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function resolvePreviewAsset(rawSrc) {
  if (!rawSrc) {
    return new URL('./assets/library/bg/tech_neural_dark_hero.png', window.location.href).href;
  }
  if (/^(https?:|data:|file:)/.test(rawSrc)) return rawSrc;
  const clean = rawSrc.replace(/^\/+/, '').replace(/^\.\.?\/+/, '').replace(/^assets\/library\//, '');
  return new URL(`./assets/library/${clean}`, window.location.href).href;
}

function renderSingleBlock(block, slideNum, totalSlides, metaLeft, metaRight) {
  const btype = block.type;
  const tpl = deckState.bundle?.templates?.[btype] || '';
  if (!tpl) return `<section class="slide-page deck-slide" data-slide="${slideNum}"><h2>Unknown block: ${esc(btype)}</h2></section>`;

  const slots = block.slots || {};
  const pageLabel = `${String(slideNum).padStart(2, '0')} / ${String(totalSlides).padStart(2, '0')}`;
  const ctx = {
    slide_num: String(slideNum),
    page_label: esc(pageLabel),
    eyebrow: esc(slots.eyebrow ?? `SECTION ${String(slideNum).padStart(2, '0')}`),
    headline: esc(slots.headline ?? ''),
    subheadline: esc(slots.subheadline ?? ''),
    cta: esc(slots.cta ?? '立即开始 →'),
    url: esc(slots.url ?? 'github.com/wppyqppt/ai-design-skills'),
    summary: esc(slots.summary ?? ''),
    quote: esc(slots.quote ?? ''),
    context: esc(slots.context ?? ''),
    author: esc(slots.author ?? ''),
    customer: esc(slots.customer ?? ''),
    role: esc(slots.role ?? ''),
    takeaway: esc(slots.takeaway ?? ''),
    left_tag: esc(slots.left_tag ?? 'BEFORE'),
    left_title: esc(slots.left_title ?? '传统方案'),
    right_tag: esc(slots.right_tag ?? 'AFTER'),
    right_title: esc(slots.right_title ?? '新一代引擎'),
    meta_left: esc(slots.meta_left ?? metaLeft),
    meta_right: esc(slots.meta_right ?? metaRight),
    hero_image: esc(resolvePreviewAsset(slots.hero_image || '')),
  };

  if (btype === 'cover_swiss') {
    const pills = Array.isArray(slots.pills) ? slots.pills : ['DESIGN TOKENS', 'OFFLINE READY', 'WCAG AA'];
    ctx.pills_html = pills.map((p) => `<span class="swiss-meta-pill">${esc(p)}</span>`).join('');
  }
  if (btype === 'content_bento_3col') {
    const items = (slots.items || []).slice(0, 3);
    ctx.items_html = items
      .map((it, idx) => {
        const feat = it.featured ? ' ads-card-featured' : '';
        return `<article class="ads-card${feat}"><div class="ads-icon-badge" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">${SVG_ICONS[idx % SVG_ICONS.length]}</svg></div><h3 class="bento-item-title">${esc(it.title || '')}</h3><p class="bento-item-desc">${esc(it.desc || '')}</p><div class="bento-item-meta">${esc(it.meta || '')}</div></article>`;
      })
      .join('');
  }
  if (btype === 'content_comparison') {
    ctx.left_items_html = (slots.left_items || []).map((x) => `<li><span class="bullet-dot"></span><span>${esc(x)}</span></li>`).join('');
    ctx.right_items_html = (slots.right_items || []).map((x) => `<li><span class="bullet-dot"></span><span>${esc(x)}</span></li>`).join('');
  }
  if (btype === 'content_media_split') {
    ctx.bullets_html = (slots.bullets || []).map((x) => `<li><span class="bullet-dot"></span><span>${esc(x)}</span></li>`).join('');
  }
  if (btype === 'content_checklist') {
    ctx.steps_html = (slots.steps || [])
      .slice(0, 4)
      .map(
        (st, idx) =>
          `<article class="step-card"><div class="step-num">${esc(st.num || String(idx + 1).padStart(2, '0'))}</div><div style="display:flex;flex-direction:column;gap:6px;"><h3 style="font-family:var(--font-display);font-size:var(--text-xl);font-weight:700;color:var(--text-primary);line-height:1.25;">${esc(st.title || '')}</h3><p style="font-size:var(--text-base);color:var(--text-secondary);line-height:1.5;">${esc(st.desc || '')}</p></div></article>`
      )
      .join('');
  }
  if (btype === 'data_kpi_hero') {
    ctx.metrics_html = (slots.metrics || [])
      .slice(0, 3)
      .map(
        (m) =>
          `<article class="ads-kpi-card"><span class="ads-kpi-delta">${esc(m.delta || '')}</span><div class="ads-kpi-value">${esc(m.value || '')}</div><div class="ads-kpi-label">${esc(m.label || '')}</div></article>`
      )
      .join('');
  }
  if (btype === 'data_bar_chart') {
    ctx.bars_html = (slots.bars || [])
      .slice(0, 5)
      .map((b) => {
        const pct = Math.max(8, Math.min(100, Number(b.pct || 50)));
        return `<div class="bar-row"><div class="bar-meta"><span class="bar-label">${esc(b.label || '')}</span><span class="bar-val">${esc(b.value || `${pct}%`)}</span></div><div class="bar-track"><div class="bar-fill" style="width:${pct}%;"></div></div></div>`;
      })
      .join('');
  }
  if (btype === 'data_funnel') {
    ctx.stages_html = (slots.stages || [])
      .slice(0, 4)
      .map((st, idx) => {
        const w = Math.max(46, Math.min(100, Number(st.width_pct || 100 - idx * 14)));
        return `<div class="funnel-stage${idx === 0 ? ' top' : ''}" style="width:${w}%;"><div style="display:flex;flex-direction:column;gap:4px;"><span style="font-family:var(--font-mono);font-size:var(--text-xs);color:var(--accent-primary);font-weight:700;">STAGE 0${idx + 1}</span><strong style="font-size:var(--text-xl);color:var(--text-primary);">${esc(st.label || '')}</strong></div><div style="text-align:right;"><div style="font-family:var(--font-mono);font-size:var(--text-2xl);font-weight:700;color:var(--text-primary);">${esc(st.value || '')}</div><div style="font-family:var(--font-mono);font-size:var(--text-xs);color:var(--text-muted);">${esc(st.rate || '')}</div></div></div>`;
      })
      .join('');
  }
  if (btype === 'data_architecture') {
    const arrow = '<div class="arch-arrow" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M5 12h14"/><path d="m13 6 6 6-6 6"/></svg></div>';
    ctx.lanes_html = (slots.lanes || [])
      .slice(0, 3)
      .map((lane, idx) => {
        const nodes = (lane.nodes || []).map((n) => `<div class="arch-node-pill">${esc(n)}</div>`).join('');
        return `${idx > 0 ? arrow : ''}<article class="ads-card${idx === 1 ? ' ads-card-featured' : ''}"><span class="ads-eyebrow">${esc(lane.tag || `LAYER 0${idx + 1}`)}</span><h3 class="bento-item-title">${esc(lane.title || '')}</h3><div style="display:flex;flex-direction:column;gap:10px;margin-top:6px;">${nodes}</div></article>`;
      })
      .join('');
  }
  if (btype === 'story_timeline') {
    ctx.milestones_html = (slots.milestones || [])
      .slice(0, 4)
      .map(
        (ms) =>
          `<article class="ads-card${ms.active ? ' ads-card-featured' : ''}"><span class="compare-tag">${esc(ms.phase || '')}</span><h3 style="font-family:var(--font-display);font-size:var(--text-xl);font-weight:700;color:var(--text-primary);line-height:1.25;">${esc(ms.title || '')}</h3><p style="font-size:var(--text-sm);color:var(--text-secondary);line-height:1.5;">${esc(ms.desc || '')}</p></article>`
      )
      .join('');
  }
  if (btype === 'story_testimonial') {
    ctx.impacts_html = (slots.impacts || [])
      .slice(0, 2)
      .map(
        (imp) =>
          `<article class="ads-kpi-card" style="flex:1;"><span class="ads-kpi-delta">${esc(imp.tag || 'IMPACT')}</span><div class="ads-kpi-value" style="font-size:var(--text-4xl);">${esc(imp.value || '')}</div><div class="ads-kpi-label">${esc(imp.label || '')}</div></article>`
      )
      .join('');
  }
  if (btype === 'story_pricing') {
    ctx.tiers_html = (slots.tiers || [])
      .slice(0, 3)
      .map((t) => {
        const feats = (t.features || [])
          .slice(0, 4)
          .map((f) => `<li><span class="bullet-dot"></span><span>${esc(f)}</span></li>`)
          .join('');
        const badge = t.badge ? `<span class="compare-tag">${esc(t.badge)}</span>` : '';
        return `<article class="ads-card${t.featured ? ' ads-card-featured' : ''}">${badge}<h3 class="bento-item-title">${esc(t.name || '')}</h3><div class="price-big">${esc(t.price || '')}</div><ul class="bullet-list" style="margin-top:8px;">${feats}</ul></article>`;
      })
      .join('');
  }

  return tpl.replace(/\{\{\s*([a-zA-Z0-9_]+)\s*\}\}/g, (_, k) => ctx[k] ?? '');
}

async function compileDeckHtmlClient(spec) {
  const ratio = spec.ratio || '16:9';
  const dim = RATIO_DIMS[ratio] || RATIO_DIMS['16:9'];
  const brandId = spec.brand || 'default_tech';
  const brandObj = await getBrandTokens(brandId);
  const vars = brandObj?.css_variables || {};
  const brandCss = `:root {\n${Object.entries(vars)
    .filter(([k]) => k.startsWith('--'))
    .map(([k, v]) => `  ${k}: ${v};`)
    .join('\n')}\n}`;

  const blocks = spec.blocks || [];
  const metaLeft = spec.meta_left || (spec.title || 'ASSEMBLED DECK').toUpperCase();
  const metaRight = spec.meta_right || `${brandId.toUpperCase()} · ${ratio}`;

  const slidesHtml = blocks
    .map((b, i) => renderSingleBlock(b, i + 1, blocks.length, metaLeft, metaRight))
    .join('\n');

  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${esc(spec.title || 'Assembled Deck')}</title>
  <style>
${deckState.bundle.base_css}
${brandCss}
  </style>
</head>
<body class="${dim.cls}">
${slidesHtml}
  <script>
${deckState.bundle.bridge_js}
  </script>
</body>
</html>`;
}

function fitDeckStage() {
  const wrap = $('#deckStageWrap');
  const shell = $('#deckStageShell');
  const iframe = $('#deckPreviewFrame');
  if (!wrap || !shell || !iframe || !deckState.spec) return;
  const dim = RATIO_DIMS[deckState.spec.ratio || '16:9'] || RATIO_DIMS['16:9'];
  const availW = Math.max(220, wrap.clientWidth - 40);
  const availH = Math.max(160, wrap.clientHeight - 40);
  const scale = Math.min(availW / dim.w, availH / dim.h, 1);

  shell.style.width = `${Math.round(dim.w * scale)}px`;
  shell.style.height = `${Math.round(dim.h * scale)}px`;
  iframe.style.width = `${dim.w}px`;
  iframe.style.height = `${dim.h}px`;
  iframe.style.transform = `scale(${scale.toFixed(4)})`;

  if ($('#deckStageMeta')) {
    $('#deckStageMeta').textContent = `${dim.w} × ${dim.h} (${deckState.spec.ratio}) · 第 ${deckState.activeSlideIdx + 1} / ${(deckState.spec.blocks || []).length} 页`;
  }
}

async function renderDeckPreview() {
  if (!deckState.bundle || !deckState.spec) return;
  const html = await compileDeckHtmlClient(deckState.spec);
  deckState.lastCompiledHtml = html;

  const iframe = $('#deckPreviewFrame');
  if (!iframe) return;
  iframe.onload = () => {
    try {
      iframe.contentWindow?.activateSlide?.(deckState.activeSlideIdx + 1);
    } catch (_) {}
    fitDeckStage();
  };
  iframe.srcdoc = html;
  renderFilmstrip();
  renderSlideInspector();
}

function renderFilmstrip() {
  const host = $('#deckFilmstrip');
  if (!host || !deckState.spec) return;
  const blocks = deckState.spec.blocks || [];
  const metaMap = {};
  (deckState.bundle?.manifest?.blocks || []).forEach((b) => {
    metaMap[b.type] = b;
  });

  host.innerHTML = blocks
    .map((blk, idx) => {
      const m = metaMap[blk.type] || { title: blk.type, group: 'block' };
      const active = idx === deckState.activeSlideIdx ? 'active' : '';
      return `
      <div class="film-card ${active}" data-idx="${idx}">
        <button class="film-select" data-idx="${idx}">
          <span class="film-num">${String(idx + 1).padStart(2, '0')}</span>
          <span class="film-title">${esc(m.title)}</span>
          <span class="film-type">${esc(blk.type)}</span>
        </button>
        <div class="film-actions">
          <button class="film-act" data-act="up" data-idx="${idx}" title="上移">↑</button>
          <button class="film-act" data-act="down" data-idx="${idx}" title="下移">↓</button>
          <button class="film-act" data-act="dup" data-idx="${idx}" title="复制">⧉</button>
          <button class="film-act danger" data-act="del" data-idx="${idx}" title="删除">✕</button>
        </div>
      </div>`;
    })
    .join('');

  $$('#deckFilmstrip .film-select').forEach((btn) => {
    btn.onclick = () => {
      deckState.activeSlideIdx = Number(btn.dataset.idx);
      const iframe = $('#deckPreviewFrame');
      try {
        iframe?.contentWindow?.activateSlide?.(deckState.activeSlideIdx + 1);
      } catch (_) {}
      fitDeckStage();
      renderFilmstrip();
      renderSlideInspector();
    };
  });

  $$('#deckFilmstrip .film-act').forEach((btn) => {
    btn.onclick = (e) => {
      e.stopPropagation();
      const idx = Number(btn.dataset.idx);
      const act = btn.dataset.act;
      const arr = deckState.spec.blocks;
      if (act === 'up' && idx > 0) {
        [arr[idx - 1], arr[idx]] = [arr[idx], arr[idx - 1]];
        deckState.activeSlideIdx = idx - 1;
      } else if (act === 'down' && idx < arr.length - 1) {
        [arr[idx + 1], arr[idx]] = [arr[idx], arr[idx + 1]];
        deckState.activeSlideIdx = idx + 1;
      } else if (act === 'dup') {
        arr.splice(idx + 1, 0, JSON.parse(JSON.stringify(arr[idx])));
        deckState.activeSlideIdx = idx + 1;
      } else if (act === 'del') {
        if (arr.length <= 1) return showToast('至少需要保留 1 页区块');
        arr.splice(idx, 1);
        deckState.activeSlideIdx = Math.max(0, Math.min(deckState.activeSlideIdx, arr.length - 1));
      }
      renderDeckPreview();
    };
  });
}

function renderSlideInspector() {
  const host = $('#deckSlideInspector');
  if (!host || !deckState.spec) return;
  const blk = deckState.spec.blocks[deckState.activeSlideIdx];
  if (!blk) return;
  const slots = blk.slots || {};

  const scalarKeys = [];
  const complexSlots = {};
  Object.entries(slots).forEach(([k, v]) => {
    if (typeof v === 'string' || typeof v === 'number') {
      scalarKeys.push([k, String(v)]);
    } else {
      complexSlots[k] = v;
    }
  });

  const scalarHtml = scalarKeys
    .map(([k, v]) => {
      const isLong = v.length > 42 || ['subheadline', 'summary', 'quote', 'context', 'takeaway'].includes(k);
      return `
      <div class="field">
        <label>${esc(k)}</label>
        ${
          isLong
            ? `<textarea class="deck-scalar-input" data-key="${esc(k)}">${esc(v)}</textarea>`
            : `<input type="text" class="deck-scalar-input" data-key="${esc(k)}" value="${esc(v)}" />`
        }
      </div>`;
    })
    .join('');

  const hasComplex = Object.keys(complexSlots).length > 0;
  const complexHtml = hasComplex
    ? `<div class="field">
         <label>结构化列表槽位 JSON（卡片 / 指标 / 柱状图 / 步骤）</label>
         <textarea id="deckComplexJson" style="font-family:var(--font-mono);font-size:11px;min-height:190px;">${esc(
           JSON.stringify(complexSlots, null, 2)
         )}</textarea>
         <button class="btn-secondary" id="applyComplexJsonBtn" style="margin-top:6px;">应用 JSON 更新</button>
       </div>`
    : '';

  host.innerHTML = `
    <div class="group-label"><span>当前页槽位 · SLIDE ${String(deckState.activeSlideIdx + 1).padStart(2, '0')}</span><span>${esc(blk.type)}</span></div>
    ${scalarHtml}
    ${complexHtml}
  `;

  let debounceTimer = null;
  const scheduleRender = () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => renderDeckPreview(), 180);
  };

  $$('#deckSlideInspector .deck-scalar-input').forEach((inp) => {
    inp.oninput = () => {
      blk.slots[inp.dataset.key] = inp.value;
      scheduleRender();
    };
  });

  const applyBtn = $('#applyComplexJsonBtn');
  if (applyBtn) {
    applyBtn.onclick = () => {
      try {
        const parsed = JSON.parse($('#deckComplexJson').value);
        Object.assign(blk.slots, parsed);
        renderDeckPreview();
        showToast('已应用结构化槽位更新');
      } catch (err) {
        showToast(`JSON 语法错误：${err.message}`);
      }
    };
  }
}

function renderBlockPalette() {
  const host = $('#deckBlockPalette');
  if (!host || !deckState.bundle) return;
  const blocks = deckState.bundle.manifest?.blocks || [];
  const groups = [
    { id: 'cover', label: 'Cover 封面' },
    { id: 'content', label: 'Content 内容' },
    { id: 'data', label: 'Data 数据' },
    { id: 'story', label: 'Story 叙事' },
  ];

  host.innerHTML = groups
    .map((g) => {
      const items = blocks.filter((b) => b.group === g.id);
      return `
      <div class="palette-group">
        <div class="palette-group-title">${g.label} (${items.length})</div>
        <div class="palette-chips">
          ${items
            .map(
              (b) => `<button class="palette-btn" data-type="${esc(b.type)}" title="${esc(b.type)}">+ ${esc(b.title)}</button>`
            )
            .join('')}
        </div>
      </div>`;
    })
    .join('');

  $$('#deckBlockPalette .palette-btn').forEach((btn) => {
    btn.onclick = () => {
      const btype = btn.dataset.type;
      const defaultSlots = JSON.parse(JSON.stringify(DEFAULT_BLOCK_SLOTS[btype] || { eyebrow: 'NEW SLIDE', headline: btype }));
      deckState.spec.blocks.push({ type: btype, slots: defaultSlots });
      deckState.activeSlideIdx = deckState.spec.blocks.length - 1;
      renderDeckPreview();
      showToast(`已追加区块：${btn.textContent.replace(/^\+\s*/, '')}`);
    };
  });
}

function syncGlobalInputs() {
  if (!deckState.spec) return;
  if ($('#deckTitleInput')) $('#deckTitleInput').value = deckState.spec.title || '';
  $$('#deckRatioBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.ratio === deckState.spec.ratio));
  $$('#deckBrandBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.brand === deckState.spec.brand));
}

function loadPreset(presetKey) {
  if (!deckState.bundle) return;
  if (presetKey === 'blank') {
    deckState.spec = {
      title: '我的自定义演示文稿',
      ratio: '16:9',
      brand: 'default_tech',
      blocks: [
        { type: 'cover_hero', slots: JSON.parse(JSON.stringify(DEFAULT_BLOCK_SLOTS.cover_hero)) },
        { type: 'content_bento_3col', slots: JSON.parse(JSON.stringify(DEFAULT_BLOCK_SLOTS.content_bento_3col)) },
        { type: 'story_cta_end', slots: JSON.parse(JSON.stringify(DEFAULT_BLOCK_SLOTS.story_cta_end)) },
      ],
    };
  } else {
    const raw = deckState.bundle.presets?.[presetKey];
    if (!raw) return showToast(`未找到预设：${presetKey}`);
    deckState.spec = JSON.parse(JSON.stringify(raw));
  }
  deckState.activeSlideIdx = 0;
  syncGlobalInputs();
  renderDeckPreview();
}

function downloadBlob(filename, text, mime) {
  const blob = new Blob([text], { type: mime });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}

async function handleExportDeckPptx() {
  if (!deckState.spec) return;
  if (!state.isLocalStudio) {
    downloadBlob('deck_spec.json', JSON.stringify(deckState.spec, null, 2), 'application/json');
    showToast('已下载 JSON 规格；本地运行 `ads studio` 可一键直出原生 .pptx');
    return;
  }
  showToast('正在导出多页原生可编辑 .pptx...');
  try {
    const resp = await fetch('/api/assemble', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ spec: deckState.spec, export_format: 'pptx' }),
    });
    const data = await resp.json();
    if (!resp.ok || !data.download_url) return showToast(`导出失败：${data.error || '未知错误'}`);
    const a = document.createElement('a');
    a.href = data.download_url;
    a.download = data.filename || 'deck.pptx';
    a.click();
    showToast(`✅ 已导出 ${data.pptx?.slides_exported || deckState.spec.blocks.length} 页可编辑 PPTX`);
  } catch (err) {
    showToast(`导出异常：${err.message}`);
  }
}

async function handleAuditDeckAllSlides() {
  if (!deckState.spec) return;
  if (!state.isLocalStudio) {
    showToast('本地运行 `ads studio` 可执行 Playwright 全页严格像素审计');
    return;
  }
  showToast('正在执行 Playwright 全页严格审计...');
  try {
    const resp = await fetch('/api/assemble', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ spec: deckState.spec, audit: true }),
    });
    const data = await resp.json();
    if (!resp.ok) return showToast(`审计失败：${data.error}`);
    const errs = data.audit?.total_errors ?? 0;
    const runs = (data.audit?.runs || []).length;
    showToast(errs === 0 ? `✅ 全部 ${runs} 页审计 PASS (0 Errors)` : `⚠️ ${runs} 页审计发现 ${errs} 项错误`);
  } catch (err) {
    showToast(`审计异常：${err.message}`);
  }
}

export async function initDeckBuilder() {
  if (deckState.loaded) {
    setTimeout(fitDeckStage, 30);
    return;
  }
  try {
    const resp = await fetch('./blocks_bundle.json', { cache: 'no-store' });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    deckState.bundle = await resp.json();
    deckState.loaded = true;
  } catch (err) {
    showToast(`加载原子区块包失败：${err.message}`);
    return;
  }

  renderBlockPalette();

  $$('#deckPresetBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => {
      $$('#deckPresetBtns .seg-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      loadPreset(btn.dataset.preset);
    };
  });

  if ($('#deckTitleInput')) {
    $('#deckTitleInput').oninput = (e) => {
      if (!deckState.spec) return;
      deckState.spec.title = e.target.value;
      renderDeckPreview();
    };
  }

  $$('#deckRatioBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => {
      if (!deckState.spec) return;
      deckState.spec.ratio = btn.dataset.ratio;
      syncGlobalInputs();
      renderDeckPreview();
    };
  });

  $$('#deckBrandBtns .seg-btn').forEach((btn) => {
    btn.onclick = () => {
      if (!deckState.spec) return;
      deckState.spec.brand = btn.dataset.brand;
      syncGlobalInputs();
      renderDeckPreview();
    };
  });

  if ($('#deckDownloadHtmlBtn')) {
    $('#deckDownloadHtmlBtn').onclick = () => {
      if (!deckState.lastCompiledHtml) return;
      downloadBlob('assembled_deck.html', deckState.lastCompiledHtml, 'text/html;charset=utf-8');
      showToast('已导出单文件离线多页 HTML');
    };
  }
  if ($('#deckExportJsonBtn')) {
    $('#deckExportJsonBtn').onclick = () => {
      if (!deckState.spec) return;
      downloadBlob('deck_spec.json', JSON.stringify(deckState.spec, null, 2), 'application/json');
      showToast('已导出 Deck JSON 规格文件');
    };
  }
  if ($('#deckExportPptxBtn')) {
    $('#deckExportPptxBtn').onclick = handleExportDeckPptx;
  }
  if ($('#deckAuditAllBtn')) {
    $('#deckAuditAllBtn').onclick = handleAuditDeckAllSlides;
  }

  if ($('#deckStageWrap')) {
    new ResizeObserver(fitDeckStage).observe($('#deckStageWrap'));
  }

  loadPreset('tech_launch_deck_6slides');
}
