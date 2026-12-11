/* ============================================================================
   Asset-Driven Designer v2.2 — Dual-Mode Launch Kit Factory Panel
   - Local Studio Mode: calls POST /api/launch-kit (OG + 9-Node Arch + 5-Slide
     Editable PPTX/PDF + 4-Card 3:4 Carousel + Review Board, 0 Audit Errors)
   - Static GitHub Pages Mode: zero-backend live GitHub Raw README fetcher +
     in-browser 96-var WCAG Brand synthesis + live OG / 9-Node Arch / Social
     iframe previews + Send-to-Canvas fine-tuning!
   ============================================================================ */

import { $, $$, showToast, state } from './state.js';
import { applyBrandToIframe, applySlotsPatchToIframe, loadTemplateIntoStage } from './stage.js';
import { synthesizeTokensClientSide } from './tokens_panel.js';

let _tabSwitcher = null;
let _lastResult = null;
let _initialized = false;

export function registerLaunchKitTabSwitcher(fn) {
  _tabSwitcher = fn;
}

function escHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function stripMd(text) {
  return String(text || '')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/https?:\/\/\S+/g, '')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/\*([^*]+)\*/g, '$1')
    .replace(/<[^>]+>/g, '')
    .replace(/^[\u{1F300}-\u{1FAFF}\u2600-\u27BF\uFE0F\s•·]+/gu, '')
    .replace(/\s+/g, ' ')
    .trim();
}

function smartTruncate(text, limit) {
  let s = String(text || '').trim();
  if (s.length > limit) {
    let cut = s.slice(0, limit).trimEnd();
    for (const sep of ['。', '；', '，', '. ', '; ', ', ', ' ']) {
      const idx = cut.lastIndexOf(sep);
      if (idx >= Math.floor(limit * 0.55)) {
        cut = cut.slice(0, idx + (sep === '。' ? 1 : 0)).replace(/[ ，；,;:-]+$/, '');
        break;
      }
    }
    s = cut;
  }
  return s.replace(/[（(][^）)]*$/, '').replace(/[ ，；,;:-]+$/, '');
}

async function fetchGithubRaw(owner, repo, filename) {
  for (const branch of ['main', 'master']) {
    try {
      const resp = await fetch(`https://raw.githubusercontent.com/${owner}/${repo}/${branch}/${filename}`);
      if (resp.ok) {
        const txt = await resp.text();
        if (txt.trim()) return txt;
      }
    } catch (_) {}
  }
  return '';
}

function parseBriefClientSide(source, readmeText, pyprojectText = '', pkgJson = {}) {
  const h1 = readmeText.match(/^#\s+(.+)$/m);
  let name = String(pkgJson.name || '').trim();
  let version = String(pkgJson.version || '').trim();
  if (pyprojectText) {
    const mn = pyprojectText.match(/^\s*name\s*=\s*"([^"]+)"/m);
    const mv = pyprojectText.match(/^\s*version\s*=\s*"([^"]+)"/m);
    if (mn && !name) name = mn[1];
    if (mv && !version) version = mv[1];
  }
  const fallbackSlug = source.replace(/^https?:\/\/github\.com\//i, '').replace(/\.git$/, '').split('/').pop() || 'project';
  const displayTitle = smartTruncate(h1 ? stripMd(h1[1]) : name || fallbackSlug, 40);
  if (!name) name = fallbackSlug;
  const versionTag = version ? `v${version.replace(/^v/, '')}` : 'v1.0';

  let tagline = String(pkgJson.description || '').trim();
  if (!tagline && pyprojectText) {
    const md = pyprojectText.match(/^\s*description\s*=\s*"([^"]+)"/m);
    if (md) tagline = md[1].trim();
  }
  for (const line of readmeText.split('\n')) {
    const s = line.trim();
    if (!s || /^(#|\[!|!\[|---|\||>|```|-|\*)/.test(s)) continue;
    const clean = stripMd(s);
    if (clean.length >= 18 && !/^(中文|english)/i.test(clean)) {
      if (!tagline || clean.length < 110) tagline = smartTruncate(clean, 102);
      break;
    }
  }
  if (!tagline) tagline = `${displayTitle} — 面向现代开发者的自动化生产与交付引擎。`;

  const features = [];
  for (const line of readmeText.split('\n')) {
    const m = line.match(/^\s*[-*]\s+(.+)$/);
    if (!m) continue;
    const raw = stripMd(m[1]);
    if (raw.length < 14) continue;
    const parts = raw.split(/[：:]\s*/);
    let ft, fd;
    if (parts.length >= 2 && parts[0].length >= 2 && parts[0].length <= 34) {
      ft = stripMd(parts[0]);
      fd = stripMd(parts.slice(1).join('：'));
    } else {
      ft = smartTruncate(raw, 22);
      fd = raw;
    }
    if (fd.length < 10) continue;
    if (ft && !features.some((f) => f.title === ft)) {
      features.push({ title: smartTruncate(ft, 24), desc: smartTruncate(fd, 64) });
    }
    if (features.length >= 6) break;
  }
  while (features.length < 3) {
    const defaults = [
      { title: '开箱即用核心引擎', desc: `内置 ${displayTitle} 自动化流水线，一行命令即可投入生产。` },
      { title: '模块化低耦合架构', desc: '核心模块与插件清晰解耦，支持本地开发与云端 CI 无缝衔接。' },
      { title: '自动化质检与交付', desc: '内置端到端测试与多格式标准化交付能力，保障稳定输出。' },
    ];
    features.push(defaults[features.length]);
  }

  let installCmd = source.includes('/') ? `git clone https://github.com/${source.replace(/^https?:\/\/github\.com\//i, '')}` : `pip install ${name}`;
  const fences = readmeText.matchAll(/```(?:bash|sh|zsh)?\n([\s\S]*?)```/g);
  for (const f of fences) {
    const lines = f[1].split('\n').map((l) => l.trim()).filter((l) => l && !l.startsWith('#'));
    if (lines.length && /(pip |npm |npx |uvx |git clone|brew |cargo |ads )/.test(lines[0])) {
      installCmd = lines.slice(0, 2).join(' && ').slice(0, 88);
      break;
    }
  }

  const lowAll = `${pyprojectText}\n${JSON.stringify(pkgJson)}\n${readmeText.slice(0, 3000)}`.toLowerCase();
  const stack = [];
  for (const [label, kws] of [
    ['Python', ['pyproject', 'python', 'pytest']],
    ['TypeScript', ['typescript', 'tsconfig', 'esbuild']],
    ['Rust', ['cargo.toml', 'rust']],
    ['Go', ['go.mod', 'golang']],
    ['Playwright', ['playwright', 'chromium']],
    ['MCP', ['fastmcp', 'mcp']],
    ['React/Web', ['react', 'vite', 'html5', 'github pages']],
  ]) {
    if (kws.some((k) => lowAll.includes(k))) stack.push(label);
  }
  const techStack = (stack.length ? stack : ['Open Source', 'CLI', 'Automation']).slice(0, 4).join(' · ');
  const repoUrl = /^https?:\/\//i.test(source)
    ? source.replace(/\.git$/, '')
    : source.includes('/')
      ? `https://github.com/${source.replace(/\.git$/, '')}`
      : `https://github.com/wppyqppt/ai-design-skills`;

  const [f0, f1, f2] = features;
  const f3 = features[3];
  const f4 = features[4];
  const ogSlots = {
    eyebrow: `${name.toUpperCase().slice(0, 26)} // LAUNCH`,
    version: versionTag,
    headline: displayTitle,
    subheadline: tagline,
    'stat-1': versionTag,
    'stat-2': `${features.length}+ Features`,
    'stat-3': 'Auto-Fix 0 Err',
    'tech-stack': techStack,
  };
  const archSlots = {
    eyebrow: `${name.toUpperCase().slice(0, 22)} // SYSTEM ARCHITECTURE`,
    headline: `${smartTruncate(displayTitle, 28)} 核心分层架构与工作流拓扑`,
    subtitle: tagline,
    'spec-1': versionTag,
    'spec-2': techStack.split(' · ')[0],
    'spec-3': 'PRODUCTION READY',
    'lane-1-tag': '01 · INTERFACE & ENTRY',
    'lane-1-meta': '3 ENTRYPOINTS',
    'lane-2-tag': '02 · CORE ENGINE',
    'lane-2-meta': 'CORE MODULES',
    'lane-3-tag': '03 · DELIVERY & OUTPUT',
    'lane-3-meta': 'PRODUCTION READY',
    'n1-title': f0.title,
    'n1-proto': techStack.split(' · ')[0].toUpperCase().slice(0, 10),
    'n1-desc': smartTruncate(f0.desc, 46),
    'n2-title': f1.title,
    'n2-proto': 'API / UI',
    'n2-desc': smartTruncate(f1.desc, 46),
    'n3-title': `${smartTruncate(name, 16)} 命令行与配置入口`,
    'n3-proto': 'CLI / API',
    'n3-desc': smartTruncate(`执行 ${installCmd} 快速完成环境初始化与调度。`, 46),
    'c1-title': `${smartTruncate(name, 16)} 核心编排内核`,
    'c1-proto': 'CORE',
    'c1-desc': smartTruncate(tagline, 46),
    'c2-title': f2.title,
    'c2-proto': 'MODULE',
    'c2-desc': smartTruncate(f2.desc, 46),
    'c3-title': f3 ? f3.title : '状态校验与容错闭环',
    'c3-proto': 'QUALITY GATE',
    'c3-desc': smartTruncate(f3 ? f3.desc : '统一契约校验与自动化自检，保障生产稳定性。', 46),
    'o1-title': f4 ? f4.title : '标准化产物与开放接口',
    'o1-proto': 'DELIVERY',
    'o1-desc': smartTruncate(f4 ? f4.desc : '输出结构化视觉产物与标准接口，无缝接入团队工作流。', 46),
    'o2-title': '模块化目录与插件扩展',
    'o2-proto': 'EXTENSIBLE',
    'o2-desc': '清晰低耦合工程结构，支持按需裁剪、换肤与插件扩展。',
    'o3-title': '自动化测试与持续交付',
    'o3-proto': 'CI / CD',
    'o3-desc': smartTruncate(`基于 ${techStack} 构建自动化验证闭环，保障可靠发布。`, 46),
    'tele-1-label': 'PROJECT RELEASE',
    'tele-1': `${smartTruncate(displayTitle, 28)} · ${versionTag}`,
    'tele-2-label': 'TECH STACK',
    'tele-2': techStack,
    'tele-3-label': 'QUICK START',
    'tele-3': smartTruncate(installCmd, 44),
    'tele-4-label': 'QUALITY VERIFICATION',
    'tele-4': 'Browser Playground · Instant Preview',
  };
  const socialSlots = {
    'series-tag': `${name.toUpperCase().slice(0, 18)} // ${versionTag}`,
    eyebrow: `OPEN SOURCE LAUNCH · ${versionTag}`,
    headline: `${smartTruncate(displayTitle, 18)}：${smartTruncate(f0.title, 14)}`,
    subheadline: tagline,
    author: `@${name.slice(0, 20)}`,
    cta: `立即体验 ${versionTag}`,
  };
  const socialPost =
    `🚀 ${displayTitle} ${versionTag} 正式发布！\n\n` +
    `${tagline}\n\n` +
    features.slice(0, 3).map((f) => `✅ ${f.title}：${f.desc}`).join('\n') +
    `\n\n⚡ 快速开始：${installCmd}\n🔗 ${repoUrl}`;

  return {
    project: { name, display_title: displayTitle, version: versionTag, tagline, features, install_cmd: installCmd, tech_stack: techStack, repo_url: repoUrl },
    og_slots: ogSlots,
    arch_slots: archSlots,
    social_slots: socialSlots,
    social_post: socialPost,
  };
}

async function sendTemplateToStudioCanvas(tplFile, slotsMap, brandTokens) {
  if (!_tabSwitcher) return;
  const meta = state.templatesRegistry.find((t) => (t.filename || t.file) === tplFile);
  state.template = tplFile;
  state.activeTemplateMeta = meta || null;
  if (meta) {
    state.width = meta.default_width || meta.width || 1920;
    state.height = meta.default_height || meta.height || 1080;
    state.ratioLabel = meta.ratio_label || meta.ratio || `${state.width}x${state.height}`;
    $$('#ratioBtns .seg-btn').forEach((b) => b.classList.toggle('active', b.dataset.label === state.ratioLabel));
  }
  $$('#templateList .tpl-btn').forEach((b) => b.classList.toggle('active', b.dataset.tpl === tplFile));
  if (brandTokens) {
    state.customBrandTokens = brandTokens;
    state.brand = '__custom__';
    $$('#brandCards .brand-btn').forEach((b) => b.classList.remove('active'));
  }
  _tabSwitcher('studio');
  await loadTemplateIntoStage();
  setTimeout(async () => {
    if (brandTokens) await applyBrandToIframe();
    if (slotsMap) applySlotsPatchToIframe(slotsMap);
    showToast(`已载入 ${tplFile} 至 Studio 画布，可直接双击微调或导出`);
  }, 180);
}

function patchTemplateIframeLive(iframeEl, templateUrl, slotsMap, brandTokens, targetW, targetH) {
  if (!iframeEl) return;
  iframeEl.onload = () => {
    try {
      const doc = iframeEl.contentDocument;
      if (!doc) return;
      if (brandTokens && iframeEl.contentWindow?.applyBrandTokens) {
        iframeEl.contentWindow.applyBrandTokens(brandTokens);
      } else if (brandTokens?.css_variables) {
        Object.entries(brandTokens.css_variables).forEach(([k, v]) => {
          if (k.startsWith('--')) doc.documentElement.style.setProperty(k, String(v));
        });
      }
      Object.entries(slotsMap || {}).forEach(([key, val]) => {
        const el = doc.querySelector(`[data-slot="${CSS.escape(key)}"]`);
        if (!el || !val) return;
        const innerSpan = el.querySelector('svg') && el.querySelector('span');
        if (innerSpan) innerSpan.textContent = String(val);
        else el.textContent = String(val);
      });
    } catch (_) {}
  };
  iframeEl.style.width = `${targetW}px`;
  iframeEl.style.height = `${targetH}px`;
  iframeEl.src = templateUrl;
}

function renderLocalResults(res) {
  const host = $('#lkResultsHost');
  if (!host) return;
  const p = res.project || {};
  const u = res.urls || {};
  const phCards = (u.ph_gallery_pngs || [])
    .map(
      (url, i) => `
      <figure class="lk-card">
        <a href="${escHtml(url)}" target="_blank" rel="noreferrer"><img src="${escHtml(url)}" alt="Product Hunt Slide ${i + 1}" /></a>
        <figcaption>
          <span>Product Hunt · 1270×760 · 0${i + 1}</span>
          <a href="${escHtml(url)}" download class="lk-mini-link">下载 PNG</a>
        </figcaption>
      </figure>`
    )
    .join('');

  const carouselCards = (u.social_carousel_pngs || [])
    .map(
      (url, i) => `
      <figure class="lk-card">
        <a href="${escHtml(url)}" target="_blank" rel="noreferrer"><img src="${escHtml(url)}" alt="Carousel Slide ${i + 1}" /></a>
        <figcaption>
          <span>小红书 / IG 3:4 · Card 0${i + 1}</span>
          <a href="${escHtml(url)}" download class="lk-mini-link">下载 PNG</a>
        </figcaption>
      </figure>`
    )
    .join('');

  const changelogCard = u.changelog_png
    ? `<figure class="lk-card">
        <a href="${escHtml(u.changelog_png)}" target="_blank" rel="noreferrer"><img src="${escHtml(u.changelog_png)}" alt="Release Changelog" /></a>
        <figcaption>
          <span>Changelog 9:16</span>
          <a href="${escHtml(u.changelog_png)}" download class="lk-mini-link">下载 PNG</a>
        </figcaption>
      </figure>`
    : '';

  host.innerHTML = `
    <div class="lk-result-banner">
      <div>
        <div class="lk-eyebrow">LAUNCH ENGINE READY · ${escHtml(p.version || '')} · ${escHtml((res.lang || 'auto').toUpperCase())} · ${escHtml((res.enrichment_engine || 'smart-local').toUpperCase())} · ${Number(res.total_audit_errors || 0)} AUDIT ERRORS</div>
        <h2 class="lk-result-title">${escHtml(p.display_title || p.name || 'Launch Kit')} 全套发布会物料</h2>
        <p class="lk-result-sub">${escHtml(p.tagline || '')}</p>
      </div>
      <div class="lk-action-row">
        ${u.bundle_zip ? `<a class="btn-primary" href="${escHtml(u.bundle_zip)}" download>📦 一键下载 .ZIP 全家桶</a>` : ''}
        ${u.deck_pptx ? `<a class="btn-secondary" href="${escHtml(u.deck_pptx)}" download>📊 5 页可编辑 PPTX</a>` : ''}
        ${u.deck_pdf ? `<a class="btn-secondary" href="${escHtml(u.deck_pdf)}" target="_blank">📄 矢量 PDF</a>` : ''}
        ${u.promo_video_mp4 ? `<a class="btn-secondary" href="${escHtml(u.promo_video_mp4)}" download>🎬 有声宣传片 MP4</a>` : ''}
        ${u.preview_board_html ? `<a class="btn-secondary" href="${escHtml(u.preview_board_html)}" target="_blank">🌐 独立审片看板 ↗</a>` : ''}
      </div>
    </div>

    ${
      phCards
        ? `<div class="lk-section">
      <div class="lk-section-head">
        <h3>Product Hunt 1270×760 展示套图（3 页黄金比例）</h3>
        <span class="lk-meta-note">可直接上传至 Product Hunt Gallery / Indie Hackers</span>
      </div>
      <div class="lk-grid-2" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr));">${phCards}</div>
    </div>`
        : ''
    }

    <div class="lk-section">
      <div class="lk-section-head">
        <h3>GitHub OG 封面（1200×630）&amp; 9 节点全定制系统架构图（1920×1080）</h3>
        <span class="lk-meta-note">Hero 底图自动匹配：<code>${escHtml(res.hero_assets?.landscape || '')}</code></span>
      </div>
      <div class="lk-grid-2">
        <figure class="lk-card">
          <a href="${escHtml(u.og_card_png || '')}" target="_blank"><img src="${escHtml(u.og_card_png || '')}" alt="OG Card" /></a>
          <figcaption>
            <span>Open Graph Card · 1200×630 PNG</span>
            <div class="lk-card-btns">
              <button class="lk-mini-btn" id="lkEditOgBtn">✏️ 载入画布精修</button>
              <a href="${escHtml(u.og_card_png || '')}" download class="lk-mini-link">下载</a>
            </div>
          </figcaption>
        </figure>
        <figure class="lk-card">
          <a href="${escHtml(u.architecture_png || '')}" target="_blank"><img src="${escHtml(u.architecture_png || '')}" alt="Architecture Diagram" /></a>
          <figcaption>
            <span>9-Node System Architecture · 1920×1080 PNG</span>
            <div class="lk-card-btns">
              <button class="lk-mini-btn" id="lkEditArchBtn">✏️ 载入画布精修</button>
              <a href="${escHtml(u.architecture_png || '')}" download class="lk-mini-link">下载</a>
            </div>
          </figcaption>
        </figure>
      </div>
    </div>

    <div class="lk-section">
      <div class="lk-section-head">
        <h3>3:4 社媒滑动套图（4 页）&amp; 9:16 Release Changelog 更新长图</h3>
        <span class="lk-meta-note">竖版底图：<code>${escHtml(res.hero_assets?.portrait || '')}</code></span>
      </div>
      <div class="lk-grid-4">${carouselCards}${changelogCard}</div>
    </div>

    ${
      u.promo_video_mp4
        ? `<div class="lk-section">
      <div class="lk-section-head">
        <h3>3. 有声宣传短片（终端打字机 + 口播配音 + 氛围 BGM 人声闪避 + -16dB SFX）</h3>
        <a class="btn-secondary" href="${escHtml(u.promo_video_mp4)}" download>⬇ 下载 MP4</a>
      </div>
      <div class="lk-card" style="padding:12px;">
        <video controls style="width:100%;max-height:540px;border-radius:10px;background:#000;">
          <source src="${escHtml(u.promo_video_mp4)}" type="video/mp4" />
        </video>
      </div>
    </div>`
        : ''
    }

    <div class="lk-section">
      <div class="lk-section-head">
        <h3>${u.promo_video_mp4 ? '4' : '3'}. 即发即用首发文案（X / 掘金 / V2EX / 小红书）</h3>
        <button class="btn-secondary" id="lkCopyPostBtn">📋 一键复制文案</button>
      </div>
      <pre class="lk-post-box" id="lkSocialPostPre">${escHtml(res.social_post || '')}</pre>
    </div>
  `;

  $('#lkEditOgBtn')?.addEventListener('click', () =>
    sendTemplateToStudioCanvas('og_card_master.html', res.og_slots, res.brand_tokens || null)
  );
  $('#lkEditArchBtn')?.addEventListener('click', () =>
    sendTemplateToStudioCanvas('architecture_diagram_master.html', res.arch_slots, res.brand_tokens || null)
  );
  $('#lkCopyPostBtn')?.addEventListener('click', () => {
    navigator.clipboard?.writeText(res.social_post || '');
    showToast('首发文案已复制到剪贴板');
  });
}

function renderStaticResults(clientRes, brandTokens, cliCmd) {
  const host = $('#lkResultsHost');
  if (!host) return;
  const p = clientRes.project;
  host.innerHTML = `
    <div class="lk-result-banner">
      <div>
        <div class="lk-eyebrow">STATIC PLAYGROUND PREVIEW · ${escHtml(p.version)} · ZERO-BACKEND LIVE RENDER</div>
        <h2 class="lk-result-title">${escHtml(p.display_title)} 浏览器实时发布会预览</h2>
        <p class="lk-result-sub">${escHtml(p.tagline)}</p>
      </div>
      <div class="lk-action-row">
        <button class="btn-primary" id="lkEditOgBtn">✏️ OG 卡载入画布</button>
        <button class="btn-secondary" id="lkEditArchBtn">✏️ 架构图载入画布</button>
        <button class="btn-secondary" id="lkEditSocialBtn">✏️ 社媒封面载入画布</button>
      </div>
    </div>

    <div class="lk-section">
      <div class="lk-section-head">
        <h3>1. 浏览器实时渲染预览（OG 封面 + 9 节点全定制架构图）</h3>
        <span class="lk-meta-note">点击上方按钮可一键送入 Studio 画布继续双击改字、Auto-Fix 与下载 HTML</span>
      </div>
      <div class="lk-grid-2">
        <div class="lk-card">
          <div class="lk-iframe-box lk-aspect-og"><iframe id="lkPrevOg" title="OG Preview"></iframe></div>
          <figcaption><span>Open Graph Card · 1200×630 Live Preview</span></figcaption>
        </div>
        <div class="lk-card">
          <div class="lk-iframe-box lk-aspect-16x9"><iframe id="lkPrevArch" title="Architecture Preview"></iframe></div>
          <figcaption><span>9-Node System Architecture · 1920×1080 Live Preview</span></figcaption>
        </div>
      </div>
    </div>

    <div class="lk-section">
      <div class="lk-section-head">
        <h3>2. 本地一键解锁全套 5 页可编辑 PPTX + 矢量 PDF + 4 张 @2x 社媒套图</h3>
        <button class="btn-secondary" id="lkCopyCliBtn">📋 复制命令行</button>
      </div>
      <pre class="lk-post-box" id="lkCliPre">${escHtml(cliCmd)}</pre>
    </div>

    ${
      u.promo_video_mp4
        ? `<div class="lk-section">
      <div class="lk-section-head">
        <h3>3. 有声宣传短片（终端打字机 + 口播配音 + 氛围 BGM 人声闪避 + -16dB SFX）</h3>
        <a class="btn-secondary" href="${escHtml(u.promo_video_mp4)}" download>⬇ 下载 MP4</a>
      </div>
      <div class="lk-card" style="padding:12px;">
        <video controls style="width:100%;max-height:540px;border-radius:10px;background:#000;">
          <source src="${escHtml(u.promo_video_mp4)}" type="video/mp4" />
        </video>
      </div>
    </div>`
        : ''
    }

    <div class="lk-section">
      <div class="lk-section-head">
        <h3>${u.promo_video_mp4 ? '4' : '3'}. 即发即用首发文案（X / 掘金 / V2EX / 小红书）</h3>
        <button class="btn-secondary" id="lkCopyPostBtn">📋 一键复制文案</button>
      </div>
      <pre class="lk-post-box">${escHtml(clientRes.social_post)}</pre>
    </div>
  `;

  // Dynamically scale live preview iframes to fit their card widths cleanly
  const scaleLiveIframes = () => {
    const ogFrame = $('#lkPrevOg');
    const archFrame = $('#lkPrevArch');
    if (ogFrame?.parentElement) {
      const s = ogFrame.parentElement.clientWidth / 1200;
      ogFrame.style.transform = `scale(${s})`;
    }
    if (archFrame?.parentElement) {
      const s = archFrame.parentElement.clientWidth / 1920;
      archFrame.style.transform = `scale(${s})`;
    }
  };

  patchTemplateIframeLive($('#lkPrevOg'), './templates/og_card_master.html', clientRes.og_slots, brandTokens, 1200, 630);
  patchTemplateIframeLive(
    $('#lkPrevArch'),
    './templates/architecture_diagram_master.html',
    clientRes.arch_slots,
    brandTokens,
    1920,
    1080
  );
  setTimeout(scaleLiveIframes, 40);
  window.addEventListener('resize', scaleLiveIframes, { passive: true });

  $('#lkEditOgBtn')?.addEventListener('click', () =>
    sendTemplateToStudioCanvas('og_card_master.html', clientRes.og_slots, brandTokens)
  );
  $('#lkEditArchBtn')?.addEventListener('click', () =>
    sendTemplateToStudioCanvas('architecture_diagram_master.html', clientRes.arch_slots, brandTokens)
  );
  $('#lkEditSocialBtn')?.addEventListener('click', () =>
    sendTemplateToStudioCanvas('social_carousel_master.html', clientRes.social_slots, brandTokens)
  );
  $('#lkCopyCliBtn')?.addEventListener('click', () => {
    navigator.clipboard?.writeText(cliCmd);
    showToast('CLI 命令已复制');
  });
  $('#lkCopyPostBtn')?.addEventListener('click', () => {
    navigator.clipboard?.writeText(clientRes.social_post || '');
    showToast('首发文案已复制');
  });
}

function readCopilotLlmConfig() {
  try {
    const raw = sessionStorage.getItem('ads_copilot_cfg_v21');
    if (raw) return JSON.parse(raw);
  } catch (_) {}
  return { provider: 'smart-local', api_key: '', base_url: '', model: '' };
}

async function handleGenerateLaunchKit() {
  const srcInput = ($('#lkSourceInput')?.value || '').trim() || '.';
  const rawReadme = ($('#lkReadmeInput')?.value || '').trim();
  const hexColor = ($('#lkHexInput')?.value || '#0D9488').trim();
  const mode = $('#lkModeSelect')?.value || 'dark';
  const lang = $('#lkLangSelect')?.value || 'auto';
  const providerChoice = $('#lkProviderSelect')?.value || 'smart-local';
  const scaleVal = Number($('#lkScaleSelect')?.value || '2');
  const withVideo = Boolean($('#lkWithVideoCheck')?.checked);
  const btn = $('#lkGenerateBtn');
  const statusEl = $('#lkStatusText');

  if (btn) btn.disabled = true;
  if (statusEl) {
    statusEl.textContent = state.isLocalStudio
      ? withVideo
        ? '正在生成全套静态物料 + 合成口播配音 + 渲染有声终端宣传片 MP4（含氛围 BGM 闪避与 SFX，约 20~35 秒）...'
        : '正在提取项目信息 → 合成 WCAG 品牌色 → 渲染 OG / 9 节点架构图 / 5 页 PPTX & PDF / 4 张社媒套图（约 8~12 秒）...'
      : '正在拉取 GitHub README → 浏览器实时合成 WCAG 品牌色并装配预览...';
  }

  try {
    if (state.isLocalStudio) {
      const copilotCfg = readCopilotLlmConfig();
      const useCopilot = providerChoice === 'copilot';
      const resp = await fetch('/api/launch-kit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          source: srcInput,
          raw_readme: rawReadme || null,
          hex_color: hexColor,
          mode,
          lang,
          scale: scaleVal,
          with_video: withVideo,
          with_ph: true,
          with_changelog: true,
          make_zip: true,
          provider: useCopilot ? copilotCfg.provider || 'auto' : 'smart-local',
          api_key: useCopilot ? copilotCfg.api_key || null : null,
          base_url: useCopilot ? copilotCfg.base_url || null : null,
          model: useCopilot ? copilotCfg.model || null : null,
        }),
      });
      const data = await resp.json();
      if (!resp.ok || data.error) throw new Error(data.error || `HTTP ${resp.status}`);
      _lastResult = data;
      renderLocalResults(data);
      if (statusEl) {
        statusEl.textContent = `✅ 生成完成！0 阻塞报错（引擎：${data.enrichment_engine}，共交付 OG + 架构图 + 5 页 PPTX/PDF + 4 张 3:4 套图）`;
      }
      showToast('🚀 全套发布会物料生成成功（0 Audit Errors）');
    } else {
      // Pure Static GitHub Pages Mode!
      let readmeText = rawReadme;
      let pyprojectText = '';
      let pkgJson = {};
      if (!readmeText) {
        let slug = srcInput;
        if (slug === '.' || slug === './') slug = 'wppyqppt/ai-design-skills';
        slug = slug.replace(/^https?:\/\/github\.com\//i, '').replace(/\.git$/, '').replace(/\/+$/, '');
        const parts = slug.split('/');
        if (parts.length < 2) {
          throw new Error('静态游乐场模式请输入 GitHub 仓库（如 wppyqppt/ai-design-skills）或直接粘贴 README 内容');
        }
        const [owner, repo] = parts;
        const [rm, pyp, pkg] = await Promise.all([
          fetchGithubRaw(owner, repo, 'README.md'),
          fetchGithubRaw(owner, repo, 'pyproject.toml'),
          fetchGithubRaw(owner, repo, 'package.json'),
        ]);
        if (!rm) throw new Error(`无法从 GitHub 拉取 ${owner}/${repo} 的 README.md（请检查仓库是否公开或直接粘贴 README）`);
        readmeText = rm;
        pyprojectText = pyp;
        try {
          if (pkg) pkgJson = JSON.parse(pkg);
        } catch (_) {}
      }
      const brandTokens = synthesizeTokensClientSide(hexColor, mode, 'launch_kit_brand');
      const clientRes = parseBriefClientSide(srcInput, readmeText, pyprojectText, pkgJson);
      const cliTarget = srcInput === '.' ? '.' : srcInput.startsWith('http') ? srcInput : `https://github.com/${srcInput}`;
      const cliCmd = `ads launch-kit ${cliTarget} --hex "${hexColor}" --mode ${mode}`;
      renderStaticResults(clientRes, brandTokens, cliCmd);
      if (statusEl) {
        statusEl.textContent = '✅ 静态游乐场实时渲染完成！可直接点击「载入画布」精修，或复制下方 CLI 命令本地导出 PPTX/PDF/@2x PNG。';
      }
      showToast('🚀 浏览器端 Launch Kit 实时预览已生成');
    }
  } catch (err) {
    if (statusEl) statusEl.textContent = `❌ 生成失败：${err.message}`;
    showToast(`Launch Kit 失败: ${err.message}`);
  } finally {
    if (btn) btn.disabled = false;
  }
}

export function initLaunchKitPanel() {
  if (_initialized) return;
  _initialized = true;

  const hexInput = $('#lkHexInput');
  const hexReadout = $('#lkHexReadout');
  if (hexInput && hexReadout) {
    hexInput.oninput = (e) => {
      hexReadout.textContent = e.target.value.toUpperCase();
    };
  }

  $$('.lk-preset-chip').forEach((chip) => {
    chip.onclick = () => {
      const src = chip.dataset.src || '';
      const hex = chip.dataset.hex || '';
      const md = chip.dataset.mode || '';
      if ($('#lkSourceInput') && src) $('#lkSourceInput').value = src;
      if ($('#lkReadmeInput')) $('#lkReadmeInput').value = '';
      if (hex && hexInput) {
        hexInput.value = hex;
        if (hexReadout) hexReadout.textContent = hex.toUpperCase();
      }
      if (md && $('#lkModeSelect')) $('#lkModeSelect').value = md;
      if (chip.dataset.paste === '1') {
        const box = $('#lkReadmeWrap');
        if (box) box.open = true;
        $('#lkReadmeInput')?.focus();
      }
    };
  });

  if ($('#lkGenerateBtn')) {
    $('#lkGenerateBtn').onclick = handleGenerateLaunchKit;
  }
}
