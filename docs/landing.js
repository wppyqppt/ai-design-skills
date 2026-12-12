(() => {
  'use strict';

  const I18N = {
    zh: {
      'nav.capabilities': '核心能力',
      'nav.suites': '模块展厅',
      'nav.masters': '模板库',
      'nav.quickstart': '快速接入',
      'nav.studioBtn': '打开 Studio →',
      'ruler.status': 'ZERO-CDN · WCAG AA 自愈 · 确定性渲染',
      'ruler.spec': '28 母版 / 520 套件模块 / 330 本地资产 / 7 品牌',
      'hero.kicker': 'AI AGENT 开源视觉设计引擎 // v2.5',
      'hero.title': '给 AI 一套\n设计工具箱',
      'hero.sub': '从海报、演示文稿到交互网页和动效，选一套模板，换上你的品牌风格，在浏览器里预览和导出。',
      'hero.copy': '复制',
      'hero.copied': '已复制',
      'hero.ctaStudio': '进入 Studio ↗',
      'hero.ctaSuites': '浏览模板 ↓',
      'spec.t1': '01 / 96变量三品牌换肤',
      'spec.t2': '02 / 有声宣传片 · SRT混音',
      'spec.t3': '03 / Bento 产品看板 @2x',
      'spec.t4': '04 / 全屏主视觉安全区',
      'spec.meta': 'REAL RENDER · 0 BLOCKING ERRORS',
      'm.1.l': '离线高定母版（24 静态 + 4 动效）',
      'm.2.l': '7 卷 Template Suites 源码模块',
      'm.3.l': '本地零版权资产（含 30 Rams 工程矢量）',
      'm.4.l': '公开 MCP 工具 + 4 个 App 内部工具',
      'pipe.eyebrow': '01 / DETERMINISTIC PIPELINE',
      'pipe.title': '为什么普通 AI 生图/写页面容易失控？',
      'pipe.desc': '通过三段可量化的工程闭环，将“抽卡式拼页面”升级为可审计、可复用、零外网依赖的生产流水线。',
      'pipe.caliper': '工程流水线游标 · 随滚动推进',
      'pipe.s1.t': '联邦资产检索，告别盲写占位符',
      'pipe.s1.b': '内置 330 个本地零版权资产（162+ SVG 图标、40 Bauhaus/HUD/Ortho/Y2K + 30 Dieter Rams 精密刻度矢量）并挂载 14 个开源仓库与 6 大外部 API，支持 CIE Lab ΔE 色差与 3×3 安全区匹配。',
      'pipe.s2.t': '96 变量生态色阶与 WCAG 强约束',
      'pipe.s2.b': '输入任意十六进制主色或参考图，自动反推中性色阶、生态三色与多背景对比度自愈，内置 7 套高定品牌预设，一套母版一键换肤零穿帮。',
      'pipe.s3.t': 'DOM + 边缘去噪像素审计与自愈',
      'pipe.s3.b': 'Playwright 常驻 BrowserPool 730ms 热质检，自动捕获文字重叠、裁切、低对比度与底图穿帮，开启 --auto-fix 自动修复后直接输出 @2x PNG、矢量 PDF 或原生可编辑 .pptx。',
      'cap.eyebrow': '02 / CORE MODULES',
      'cap.title': '四套开箱即用的生产引擎',
      'cap.desc': '既可通过统一 CLI 与 MCP 让 AI Agent 自动调用，也能在浏览器打开 Visual Web Studio 实时精修。',
      'cap.1.t': '一键项目发布会物料工厂',
      'cap.1.d': '指向任意本地仓库、README 或 GitHub URL，一条命令全自动生成：96 变量品牌 Token + 1200×630 OG 封面 + 9 节点系统架构图 + 5 页可编辑 .pptx/.pdf + 4 张 3:4 社媒套图（可选 --with-video 追加有声宣传片）。',
      'cap.1.cta': '在 Studio 中试用 Launch Kit →',
      'cap.2.t': '微信公众号免失效排版与封面引擎',
      'cap.2.d': '粘贴 Markdown 实时切换 4 套杂志/科技/极简/活力皮肤，全部样式烘焙为纯行内 style="..."，直接复制到公众号后台零丢失，同步导出 750px 手机一图流长图与 2.35:1 头条封面。',
      'cap.2.cta': '在 Studio 中试用公众号引擎 →',
      'cap.3.t': '7 套内置品牌预设 & 实时色阶检查',
      'cap.3.d': '点击下方任意品牌预设预览其底色、主强调色与适用场景；所有预设均严格通过 96 变量零外链契约与多背景 WCAG AA 校验。',
      'cap.4.t': '确定性代码动效 & Antigravity MCP App',
      'cap.4.d': '基于纯函数 window.renderAt(t) 与双渲帧确定性校验，支持纯文案 TTS 生成 MP3 + SRT 呼吸停顿自动切镜 + -16dB SFX 与 BGM 闪避混音；同步提供 Antigravity 侧边栏交互式 Design Studio 插件。',
      'cap.4.cta': '查看 MCP 接入配置 ↓',
      'suites.eyebrow': '03 / TEMPLATE SUITES · 7 VOLUMES · 520 MODULES',
      'suites.title': '7 卷 520 模块高定源码展厅',
      'suites.desc': '覆盖 WebGL 着色器、确定性代码动效、Awwwards 级网页交互、B 端数据可视化、印刷海报/PPT 与 Remotion 电影级视频工程。',
      'suites.f.all': '全部 7 卷 (520)',
      'suites.f.html': 'HTML5 交互展厅 (300)',
      'suites.f.remotion': 'Remotion 视频工程 (220)',
      'masters.eyebrow': '04 / OFFLINE MASTERS SPECIMEN',
      'masters.title': '模板库',
      'gallery.featured': '精选',
      'gallery.motion': '动效',
      'gallery.all': '全部 28',

      'masters.desc': '点击任意样张直接进入 Studio 工作台换肤、改字与导出；新增 CAD 泳道架构图、科研双轴信息图、品牌活文档、奢品画册海报与 Canvas 镜头运镜母版。',
      'masters.allBtn': '在 Studio 中浏览全部 28 套母版 →',
      'qs.eyebrow': '05 / 30-SECOND INTEGRATION',
      'qs.title': '30 秒接入你的 AI Agent',
      'qs.desc': '支持 Antigravity、Claude Code、Cursor 与 Codex；既可一键安装标准 Skill，也可通过 FastMCP Server 直接调用全部 12 个设计工具。',
      'qs.cliHead': 'BASH // CLI 与 SKILL 一键安装',
      'qs.mcpHead': 'JSON // MCP SERVER 即贴即用配置',
      'footer.note': 'MIT 开源协议 · 所有展示成图均由 ai-design-skills 自身渲染并通过零报错质检'
    },
    en: {
      'nav.capabilities': 'Capabilities',
      'nav.suites': 'Modules',
      'nav.masters': 'Templates',
      'nav.quickstart': 'Quick start',
      'nav.studioBtn': 'Launch Studio →',
      'ruler.status': 'ZERO-CDN · WCAG AA AUTO-FIX · DETERMINISTIC RENDER',
      'ruler.spec': '28 MASTERS / 520 SUITE MODULES / 330 LOCAL ASSETS / 7 BRANDS',
      'hero.kicker': 'OPEN-SOURCE VISUAL DESIGN ENGINE FOR AI AGENTS // v2.5',
      'hero.title': 'A design kit\nfor AI agents',
      'hero.sub': 'Choose a template, apply your brand and preview the result in your browser. Create posters, slides, interactive sites and motion graphics.',
      'hero.copy': 'Copy',
      'hero.copied': 'Copied',
      'hero.ctaStudio': 'Open Studio ↗',
      'hero.ctaSuites': 'Templates ↓',
      'spec.t1': '01 / 96-Var Brand Skinning',
      'spec.t2': '02 / Narrated Promo · SRT Mix',
      'spec.t3': '03 / Bento Dashboard @2x',
      'spec.t4': '04 / Safe-Zone Hero Composite',
      'spec.meta': 'REAL RENDER · 0 BLOCKING ERRORS',
      'm.1.l': 'Offline Masters (24 Static + 4 Motion)',
      'm.2.l': 'Template Suites Modules (7 Volumes)',
      'm.3.l': 'Bundled Zero-Copyright Assets (incl. 30 Rams SVGs)',
      'm.4.l': 'Public MCP Tools + 4 App-Only Tools',
      'pipe.eyebrow': '01 / DETERMINISTIC PIPELINE',
      'pipe.title': 'Why generic AI layout generation breaks in production.',
      'pipe.desc': 'Three measurable engineering stages replace random visual guesswork with an auditable, zero-CDN production pipeline.',
      'pipe.caliper': 'PIPELINE VERNIER · SCROLL-DRIVEN',
      'pipe.s1.t': 'Federated Asset Retrieval, Zero Placeholders',
      'pipe.s1.b': '330 bundled local assets (162+ SVG icons, 40 Bauhaus/HUD/Ortho/Y2K + 30 Dieter Rams precision technical SVGs) plus 14 GitHub repos & 6 external APIs with CIE Lab ΔE and 3×3 safe-zone matching.',
      'pipe.s2.t': '96-Var Ecological Tokens & WCAG Healing',
      'pipe.s2.b': 'Synthesize full neutral ramps, ecological tertiary hues, and multi-background WCAG AA contrast fixes from any hex color or reference image, alongside 7 built-in brand presets.',
      'pipe.s3.t': 'DOM + Edge-Trimmed Pixel Audit & Auto-Fix',
      'pipe.s3.b': 'Persistent Playwright BrowserPool (~730ms warm audit) catches overlaps, clipping, and low-contrast strokes over photos, auto-heals via --auto-fix, and exports @2x PNG, vector PDF, or native .pptx.',
      'cap.eyebrow': '02 / CORE MODULES',
      'cap.title': 'Four Production Engines, Ready Out of the Box',
      'cap.desc': 'Invoke programmatically via unified `ads` CLI & FastMCP tools, or refine live in the browser-based Visual Web Studio.',
      'cap.1.t': 'One-Command Launch Kit Factory',
      'cap.1.d': 'Point at any local repo, README, or GitHub URL to generate a full verified kit: 96-var Brand Tokens + 1200×630 OG Card + 9-node Architecture Diagram + 5-slide editable .pptx/.pdf + 4 Social Cards (+ optional --with-video MP4).',
      'cap.1.cta': 'Try Launch Kit in Studio →',
      'cap.2.t': 'WeChat Official Account Publishing Engine',
      'cap.2.d': 'Paste Markdown to render 4 editorial/tech/minimal/vibrant skins baked into 100% inline style="..." attributes that survive copy-paste into mp.weixin.qq.com, plus 750px mobile long-image PNG & 2.35:1 cover.',
      'cap.2.cta': 'Try WeChat Studio →',
      'cap.3.t': '7 Built-In Brand Presets & Live Swatch Inspector',
      'cap.3.d': 'Click any preset below to inspect its canvas, primary accent, and target tone. Every preset enforces the 96-variable zero-CDN contract and WCAG AA legibility.',
      'cap.4.t': 'Deterministic Code Motion & Antigravity MCP App',
      'cap.4.d': 'Pure window.renderAt(t) frames with double-render determinism verification, TTS voiceover + SRT breath-pause cutting, -16dB SFX & BGM ducking, plus an interactive Antigravity side-pane Design Studio.',
      'cap.4.cta': 'Jump to MCP Setup ↓',
      'suites.eyebrow': '03 / TEMPLATE SUITES · 7 VOLUMES · 520 MODULES',
      'suites.title': '7-Volume High-Craft Source Suites (520 Modules)',
      'suites.desc': 'Spanning 3D/WebGL shaders, deterministic HTML motion, Awwwards micro-interactions, enterprise data visualization, print/PPT decks, and Remotion cinema pipelines.',
      'suites.f.all': 'All 7 Volumes (520)',
      'suites.f.html': 'HTML5 Galleries (300)',
      'suites.f.remotion': 'Remotion Pipelines (220)',
      'masters.eyebrow': '04 / OFFLINE MASTERS SPECIMEN',
      'masters.title': 'Templates',
      'gallery.featured': 'Featured',
      'gallery.motion': 'Motion',
      'gallery.all': 'All 28',

      'masters.desc': 'Click any specimen to open it directly in Visual Studio for live skinning, slot editing, and export—including new CAD Swimlane, Science Dual-Axis, Living Brand Spec, Luxury Monograph, and Canvas Camera masters.',
      'masters.allBtn': 'Browse All 28 Masters in Studio →',
      'qs.eyebrow': '05 / 30-SECOND INTEGRATION',
      'qs.title': 'Connect Your AI Agent in 30 Seconds',
      'qs.desc': 'Works natively with Antigravity, Claude Code, Cursor, and Codex via standard `skills` CLI or FastMCP stdio server exposing all 12 public tools.',
      'qs.cliHead': 'BASH // CLI & SKILLS QUICK INSTALL',
      'qs.mcpHead': 'JSON // FASTMCP SERVER CONFIG',
      'footer.note': 'MIT License · Every showcase image above was rendered by ai-design-skills itself with 0 blocking audit errors'
    }
  };

  const SPECIMENS = [
    {
      src: './showcase/brand_switch_comparison.png',
      zh: '同一套 HTML5 母版注入 3 组 96 变量 Brand Token，一键换肤零布局偏移',
      en: 'Single HTML5 master skinned across 3× 96-variable Brand Tokens with zero layout shift',
      tag: '96-VAR TOKEN ENGINE · @2x PNG'
    },
    {
      src: './showcase/promo_v2_release.gif',
      zh: '纯函数 window.renderAt(t) 确定性渲染 + SRT 呼吸停顿切镜 + -16dB 音效混音',
      en: 'Deterministic window.renderAt(t) frames + SRT breath-pause cuts + -16dB SFX mix',
      tag: 'MOTION SHOWREEL · 30FPS DETERMINISTIC'
    },
    {
      src: './showcase/bento_showcase.png',
      zh: 'Bento Grid 产品发布看板，通过 DOM 溢出检测与像素级对比度阻断审计',
      en: 'Bento Grid product dashboard verified by DOM overflow and pixel-level contrast audit',
      tag: 'UI BENTO MASTER · 1920×1080'
    },
    {
      src: './showcase/hero_composite.png',
      zh: '全屏摄影底图 + 3×3 安全区自动择位 + 自适应渐变遮罩确保 WCAG AA ≥ 4.5:1',
      en: 'Full-bleed photography + 3×3 safe-zone placement + adaptive scrim for WCAG AA ≥ 4.5:1',
      tag: 'HERO COMPOSITE · PIXEL AUDIT PASS'
    }
  ];

  const CLI_CMDS = {
    skills: 'npx skills add wppyqppt/ai-design-skills',
    pip: 'pip install -e . && ads ingest && ads studio',
    launch: 'ads launch-kit . --hex "#E64815" --out-dir ./exports/launch'
  };

  const SUITES = [
    {
      vol: 'VOL.01',
      id: 'vol1_3d_webgl_fx',
      group: 'html',
      kind: 'HTML / WebGL',
      modules: 60,
      zhTitle: '3D / WebGL 着色器与创意编程特效',
      zhSub: '流体场、粒子星云、光线步进与交互式着色器画布',
      enTitle: '3D / WebGL Shaders & Creative Coding FX',
      enSub: 'Fluid fields, particle nebulae, raymarching & interactive shader canvases'
    },
    {
      vol: 'VOL.02',
      id: 'vol2_motion_html',
      group: 'html',
      kind: 'HTML Motion',
      modules: 60,
      zhTitle: '确定性代码动效与视频编排',
      zhSub: '动力学字效、时间轴分镜、相机推拉与无头帧渲染',
      enTitle: 'Deterministic Code Motion & Video Choreography',
      enSub: 'Kinetic typography, timeline storyboards, camera rigs & headless frame export'
    },
    {
      vol: 'VOL.03',
      id: 'vol3_awwwards_web',
      group: 'html',
      kind: 'Awwwards Web',
      modules: 60,
      zhTitle: 'Awwwards 级交互网页与微交互组件',
      zhSub: '滚动叙事落地页、磁性控件、编辑网格与空间转场',
      enTitle: 'Awwwards-Grade Interactive Web & Micro-Interactions',
      enSub: 'Scroll-narrative landing pages, magnetic controls, editorial grids & transitions'
    },
    {
      vol: 'VOL.04',
      id: 'vol4_dataviz_app',
      group: 'html',
      kind: 'DataViz / App',
      modules: 60,
      zhTitle: '高级数据可视化、B 端工具与 App 原型',
      zhSub: '工业遥测仪表盘、金融图表、拓扑图与生产力工作台',
      enTitle: 'Advanced DataViz, Enterprise Tools & App Prototypes',
      enSub: 'Industrial telemetry dashboards, charts, topologies & productivity workspaces'
    },
    {
      vol: 'VOL.05',
      id: 'vol5_posters_ppt_print',
      group: 'html',
      kind: 'Print / PPT',
      modules: 60,
      zhTitle: '全风格海报、PPT 12 页母版与出版文档',
      zhSub: '瑞士印刷海报、奢品画册、品牌活文档与原生可编辑 PPT',
      enTitle: 'Posters, 12-Slide PPT Masters & Editorial Print',
      enSub: 'Swiss posters, luxury monographs, living brand specs & native editable PPTX'
    },
    {
      vol: 'VOL.06',
      id: 'vol6_remotion_120',
      group: 'remotion',
      kind: 'Remotion TS',
      modules: 120,
      zhTitle: 'Remotion 专项全场景工程 (120 模块)',
      zhSub: 'React/TypeScript 参数化视频组件、字幕同步与批量渲染管线',
      enTitle: 'Remotion Full-Scenario Engineering (120 Modules)',
      enSub: 'Parameterized React/TS video components, caption sync & batch render pipelines'
    },
    {
      vol: 'VOL.07',
      id: 'vol7_remotion_cinema_ai',
      group: 'remotion',
      kind: 'Remotion Cinema',
      modules: 100,
      zhTitle: 'Remotion 行业剧本 / 镜头语言 / AI 管线 (100 模块)',
      zhSub: '电影级运镜语法、产品发布剧本模板与多模态 AI 合成工作流',
      enTitle: 'Remotion Cinema Scripts, Camera Grammar & AI Pipelines (100 Modules)',
      enSub: 'Cinematic camera grammar, launch script templates & multimodal AI synthesis'
    }
  ];

  const BRANDS = [
    { id: 'default_tech', name: 'default_tech', bg: '#070B14', accent: '#38BDF8', zh: '深海科技暗黑 · 开发者工具与架构图默认预设', en: 'Deep tech dark · Default preset for developer tools & architecture diagrams' },
    { id: 'editorial_minimal', name: 'editorial_minimal', bg: '#F6F3EC', accent: '#A62E0F', zh: '暖纸编辑极简 · 出版物、公众号与汇报文稿', en: 'Warm editorial paper · Publications, WeChat articles & executive decks' },
    { id: 'vibrant_campaign', name: 'vibrant_campaign', bg: '#140D26', accent: '#FF785A', zh: '高能活动撞色 · 发布会海报与社媒吸睛套图', en: 'High-energy campaign · Launch posters & social carousels' },
    { id: 'celadon_day', name: 'celadon_day', bg: '#F2F6F4', accent: '#1E7F6D', zh: '青瓷日光（v2.4 新增）· 东方克制美学与奢品画册', en: 'Celadon Day (v2.4) · Restrained porcelain light & luxury monographs' },
    { id: 'celadon_night', name: 'celadon_night', bg: '#0B1614', accent: '#2DD4BF', zh: '青瓷暗夜（v2.4 新增）· 低眩光暗房审片与精密看板', en: 'Celadon Night (v2.4) · Low-glare darkroom & precision dashboards' },
    { id: 'riotgrid_brutal', name: 'riotgrid_brutal', bg: '#FAF9F5', accent: '#D92B2B', zh: '粗野网格（v2.4 新增）· 瑞士宣言海报与高反差年鉴', en: 'Riotgrid Brutal (v2.4) · Swiss manifesto posters & high-contrast annuals' },
    { id: 'wonder_forest', name: 'wonder_forest', bg: '#0C1A13', accent: '#34D399', zh: '秘境森林（v2.5 新增）· 生态深绿与自然科技叙事', en: 'Wonder Forest (v2.5) · Ecological deep green & climate/bio-tech narratives' }
  ];

  let currentLang = 'zh';
  let currentSpecimen = 0;
  let currentBrand = 0;
  let currentSuiteFilter = 'all';

  let gallery = [];
  function renderGallery() {
    const group = document.querySelector('.gallery-tabs [aria-pressed=true]').dataset.group;
    const featured = ['web_editorial_storefront', 'poster_swiss_grid', 'web_retro_os_showcase', 'ui_bento_showcase'];
    const items = group === 'featured' ? featured.map(id => gallery.find(t => t.id === id)).filter(Boolean)
      : gallery.filter(t => group === 'all' || (group === 'motion' ? t.is_motion : t.tag === 'WEB'));
    document.querySelector('.masters-grid').replaceChildren(...items.map(t => {
      const link = document.createElement('a');
      link.className = 'master-card';
      link.href = './studio.html?template=' + encodeURIComponent(t.id);
      const name = currentLang === 'en' ? t.id.replaceAll('_', ' ') : t.title.split('（')[0];
      link.innerHTML = '<div class="master-thumb"><img alt="" loading="lazy"></div><div class="master-info"><span class="master-name"></span><span aria-hidden="true">↗</span></div>';
      link.querySelector('img').src = './showcase/thumbs/' + t.id + '.png';
      link.querySelector('.master-name').textContent = name;
      return link;
    }));
  }

  function applyLang(lang) {
    currentLang = lang;
    document.documentElement.lang = lang === 'en' ? 'en' : 'zh-CN';
    document.querySelectorAll('.lang-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.lang === lang);
    });
    const dict = I18N[lang];
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.dataset.i18n;
      if (dict[key]) el.textContent = dict[key];
    });
    renderGallery();
    renderSpecimenCaption();
    renderSuites();
    renderBrandReadout();
  }

  function renderSpecimenCaption() {
    const spec = SPECIMENS[currentSpecimen];
    const cap = document.getElementById('specimenCaption');
    const tag = document.getElementById('specimenTag');
    if (cap) cap.textContent = currentLang === 'en' ? spec.en : spec.zh;
    if (tag) tag.textContent = spec.tag;
  }

  function setSpecimen(idx) {
    currentSpecimen = idx;
    const frame = document.getElementById('specimenFrame');
    const img = document.getElementById('specimenImg');
    document.querySelectorAll('.specimen-tab').forEach((btn, i) => {
      btn.classList.toggle('active', i === idx);
    });
    if (frame && img) {
      frame.classList.add('switching');
      setTimeout(() => {
        img.src = SPECIMENS[idx].src;
        renderSpecimenCaption();
        frame.classList.remove('switching');
      }, 120);
    }
  }

  function renderSuites() {
    const host = document.getElementById('suitesTable');
    if (!host) return;
    const filtered = SUITES.filter(s => currentSuiteFilter === 'all' || s.group === currentSuiteFilter);
    const viewLabel = currentLang === 'en' ? 'Browse Repo ↗' : '查看源码 ↗';
    const modUnit = currentLang === 'en' ? 'modules' : '模块';
    host.innerHTML = filtered.map(s => `
      <div class="suite-row">
        <div class="suite-vol">${s.vol}</div>
        <div>
          <div class="suite-title">${currentLang === 'en' ? s.enTitle : s.zhTitle}</div>
          <div class="suite-sub">${currentLang === 'en' ? s.enSub : s.zhSub}</div>
        </div>
        <div class="suite-kind">${s.kind}</div>
        <div class="suite-count">${s.modules} ${modUnit}</div>
        <a class="suite-link" href="https://github.com/wppyqppt/ai-design-skills/tree/main/template-suites/${s.id}" target="_blank" rel="noreferrer">${viewLabel}</a>
      </div>
    `).join('');
  }

  function renderBrandReadout() {
    const b = BRANDS[currentBrand];
    const el = document.getElementById('brandReadout');
    if (!el) return;
    el.textContent = `${b.name}  ·  BG ${b.bg} / ACCENT ${b.accent}  —  ${currentLang === 'en' ? b.en : b.zh}`;
  }

  function initBrands() {
    const bar = document.getElementById('brandSwatchBar');
    if (!bar) return;
    bar.innerHTML = BRANDS.map((b, i) => `
      <button type="button" class="brand-chip ${i === 0 ? 'active' : ''}" data-brand-idx="${i}">
        <span class="swatch-pair"><i style="background:${b.bg}"></i><i style="background:${b.accent}"></i></span>
        <span>${b.name}</span>
      </button>
    `).join('');
    bar.addEventListener('click', e => {
      const btn = e.target.closest('.brand-chip');
      if (!btn) return;
      currentBrand = Number(btn.dataset.brandIdx);
      bar.querySelectorAll('.brand-chip').forEach((c, idx) => c.classList.toggle('active', idx === currentBrand));
      renderBrandReadout();
    });
    renderBrandReadout();
  }

  function initCliDock() {
    const cmdEl = document.getElementById('cliCmdText');
    const copyBtn = document.getElementById('cliCopyBtn');
    let activeKey = 'skills';
    document.querySelectorAll('.cli-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        activeKey = tab.dataset.cli;
        document.querySelectorAll('.cli-tab').forEach(t => t.classList.toggle('active', t === tab));
        if (cmdEl) cmdEl.textContent = CLI_CMDS[activeKey];
      });
    });
    if (copyBtn) {
      copyBtn.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(CLI_CMDS[activeKey]);
        } catch (_) {}
        copyBtn.classList.add('copied');
        const label = copyBtn.querySelector('span');
        if (label) label.textContent = I18N[currentLang]['hero.copied'];
        setTimeout(() => {
          copyBtn.classList.remove('copied');
          if (label) label.textContent = I18N[currentLang]['hero.copy'];
        }, 1600);
      });
    }
    document.querySelectorAll('[data-copy-target]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const target = document.getElementById(btn.dataset.copyTarget);
        if (!target) return;
        try {
          await navigator.clipboard.writeText(target.innerText);
        } catch (_) {}
        const prev = btn.textContent;
        btn.textContent = I18N[currentLang]['hero.copied'];
        setTimeout(() => { btn.textContent = prev; }, 1500);
      });
    });
  }

  function initScrollMotion() {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const reveals = document.querySelectorAll('[data-reveal]');
    if (reduced || !('IntersectionObserver' in window)) {
      reveals.forEach(el => el.classList.add('is-visible'));
    } else {
      const io = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0.14 });
      reveals.forEach(el => io.observe(el));
    }

    // Scroll-driven vernier caliper (1:1 scrub with scroll progress, reverses smoothly on scroll up)
    const caliperSection = document.getElementById('pipeline');
    const caliperFill = document.getElementById('caliperFill');
    const caliperPct = document.getElementById('caliperPct');
    if (!caliperSection || !caliperFill) return;
    if (reduced) {
      caliperFill.style.width = '100%';
      if (caliperPct) caliperPct.textContent = '100%';
      return;
    }

    const updateCaliper = () => {
      const rect = caliperSection.getBoundingClientRect();
      const vh = window.innerHeight || 900;
      const raw = (vh * 0.85 - rect.top) / (rect.height + vh * 0.35);
      const progress = Math.max(0, Math.min(1, raw));
      const pct = Math.round(progress * 100);
      caliperFill.style.width = `${pct}%`;
      if (caliperPct) caliperPct.textContent = `${String(pct).padStart(3, '0')}%`;
    };
    window.addEventListener('scroll', updateCaliper, { passive: true });
    window.addEventListener('resize', updateCaliper, { passive: true });
    updateCaliper();
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.lang-btn').forEach(btn => {
      btn.addEventListener('click', () => applyLang(btn.dataset.lang));
    });
    document.querySelectorAll('.specimen-tab').forEach((btn, idx) => {
      btn.addEventListener('click', () => setSpecimen(idx));
    });
    document.querySelectorAll('.filter-pill').forEach(pill => {
      pill.addEventListener('click', () => {
        currentSuiteFilter = pill.dataset.filter;
        document.querySelectorAll('.filter-pill').forEach(p => p.classList.toggle('active', p === pill));
        renderSuites();
      });
    });

    const toggle = document.querySelector('.menu-toggle');
    const menu = document.querySelector('.topnav');
    function showMenu(open) {
      toggle.setAttribute('aria-expanded', String(open));
      menu.classList.toggle('open', open);
    }
    toggle.onclick = () => showMenu(!menu.classList.contains('open'));
    document.addEventListener('click', e => {
      if (!toggle.contains(e.target)) showMenu(false);
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && menu.classList.contains('open')) {
        showMenu(false);
        toggle.focus();
      }
    });
    const tabs = document.querySelectorAll('.gallery-tabs button');
    tabs.forEach(tab => tab.onclick = () => {
      tabs.forEach(btn => btn.setAttribute('aria-pressed', String(btn === tab)));
      renderGallery();
    });
    fetch('./templates_registry.json').then(r => r.json()).then(data => {
      gallery = data.templates;
      renderGallery();
    }).catch(() => {
      document.querySelector('.gallery-tabs').hidden = true;
      document.querySelector('.masters-grid').innerHTML = '<a href="./studio.html">Studio ↗</a>';
    });
    initBrands();
    initCliDock();
    applyLang('zh');
    initScrollMotion();
  });
})();
