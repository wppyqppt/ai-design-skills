/* ============================================================================
   Asset-Driven Designer v2.3 — Dual-Mode WeChat Official Account Studio Panel
   - Zero-backend real-time Markdown -> WeChat-safe Inline-Style HTML renderer
   - One-click Rich HTML Clipboard copy (pasting into mp.weixin.qq.com keeps
     100% styling with ZERO external <style> or CSS variables!)
   - Local Studio Mode: calls POST /api/wechat to also render 750px full-page
     mobile long-image PNG & paired 2.35:1 (900x383 @2x) headline cover PNG!
   ============================================================================ */

import { $, $$, showToast, state } from './state.js';
import { applySlotsPatchToIframe, loadTemplateIntoStage } from './stage.js';

let _tabSwitcher = null;
let _initialized = false;
let _latestInlineHtml = '';
let _latestCoverSlots = null;

export function registerWechatTabSwitcher(fn) {
  _tabSwitcher = fn;
}

const WECHAT_THEMES = {
  editorial_serif: {
    name: '编辑杂志 · 暖纸赤陶',
    accent: '#A62E0F',
    accent_soft: '#FDF3EF',
    accent_border: '#F0C5B8',
    page_bg: '#FFFFFF',
    surface_bg: '#FAF7F2',
    text_primary: '#1F1D1B',
    text_secondary: '#47433E',
    text_muted: '#7D756D',
    code_bg: '#1B1918',
    code_text: '#F5F2ED',
    border: '#E9E2D8',
    heading_font: "'Songti SC', 'Noto Serif SC', Georgia, serif",
    body_font: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif",
  },
  tech_blueprint: {
    name: '科技蓝图 · 清爽专栏',
    accent: '#0284C7',
    accent_soft: '#F0F9FF',
    accent_border: '#BAE6FD',
    page_bg: '#FFFFFF',
    surface_bg: '#F8FAFC',
    text_primary: '#0F172A',
    text_secondary: '#334155',
    text_muted: '#64748B',
    code_bg: '#0F172A',
    code_text: '#E2E8F0',
    border: '#E2E8F0',
    heading_font: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', sans-serif",
    body_font: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', 'Microsoft YaHei', sans-serif",
  },
  emerald_minimal: {
    name: '祖母绿极简 · 产品发布',
    accent: '#0D9488',
    accent_soft: '#F0FDFA',
    accent_border: '#99F6E4',
    page_bg: '#FFFFFF',
    surface_bg: '#F8FAFC',
    text_primary: '#111827',
    text_secondary: '#374151',
    text_muted: '#6B7280',
    code_bg: '#0B1519',
    code_text: '#E6FFFA',
    border: '#E5E7EB',
    heading_font: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', sans-serif",
    body_font: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', 'Microsoft YaHei', sans-serif",
  },
  vibrant_coral: {
    name: '活力珊瑚 · 干货运营',
    accent: '#EA580C',
    accent_soft: '#FFF7ED',
    accent_border: '#FED7AA',
    page_bg: '#FFFFFF',
    surface_bg: '#FFFBF7',
    text_primary: '#1C1917',
    text_secondary: '#44403C',
    text_muted: '#78716C',
    code_bg: '#1C1917',
    code_text: '#FAF5F0',
    border: '#E7E5E4',
    heading_font: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', sans-serif",
    body_font: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', 'Microsoft YaHei', sans-serif",
  },
};

const SAMPLE_ARTICLES = {
  launch: `# AI Design Skills v2.3：一条命令，生成公众号推文、PPT 与有声短视频

我们把「资产检索、品牌色阶、视觉质检、可编辑 PPTX 与确定性动效」收口进了同一套开源引擎，现在连微信公众号排版与 2.35:1 头条封面也能一键直出。

> [!TIP]
> 微信公众平台后台会过滤外部 \`<style>\` 与 CSS 变量。本排版器将全部样式自动烘焙为纯行内 \`style="..."\`，点击复制后直接粘贴进公众号编辑器，**100% 保留编号标题、重点卡片、斑马纹表格与深色代码块**。

## 为什么传统 AI 出图总差最后一口气？

很多工具能生成单张“看起来不错”的图，但到了真实发布场景立刻露馅：文字和背景对比度不够、换个比例就溢出、想改两个字还得重新抽卡。

- **安全区感知检索**：自动识别底图留白区与主色，告别文字压图看不清。
- **像素级 Auto-Fix 自愈**：自动检测溢出、越界、低对比与穿帮，多轮微调直达 ==0 报错==。
- **多端格式一次交付**：同步输出 \`@2x PNG\`、矢量 PDF、原生可编辑 \`.pptx\` 与带 BGM 闪避的 MP4。

## 核心能力对比一览

| 维度 | 传统手工排版 | AI Design Skills v2.3 |
| --- | --- | --- |
| 品牌换肤 | 逐个元素改色（~30 分钟） | 96 变量 WCAG 自动合成（< 1 秒） |
| 公众号推文 | 第三方编辑器反复调样式 | Markdown 实时渲染 + 纯行内一键复制 |
| 视频与动效 | 剪映手工对口播切镜 | 纯文案一键配音 + 氛围 BGM 人声闪避 |

## 三步快速开始

\`\`\`bash
git clone https://github.com/wppyqppt/ai-design-skills.git
pip install -e .
ads wechat ./article.md --theme editorial_serif
\`\`\`

> 好的设计工具不该增加你的排版负担，而是让创作者把时间留给观点本身。`,

  tech: `# 拆解像素级 Auto-Fix 自愈引擎：如何让 AI 排版做到零溢出？

做自动化视觉生成时，最难的从来不是“画出来”，而是“保证每一次渲染都绝对不溢出、不重叠、不断行、对比度达标”。

> [!IMPORTANT]
> 我们把 Playwright 浏览器引擎变成了一套**视觉编译器**：先测量每个节点的计算几何与底层像素亮度，再按最小侵入策略自动修复，直到 0 Error 才放行导出。

## 第一层：DOM 几何与安全边距扫描

1. 检查每个文本节点的 \`scrollWidth > clientWidth\` 与 \`scrollHeight > clientHeight\`。
2. 校验所有核心内容是否落在短边 6% 安全边距以内。
3. 拦截孤立标点、极端行长与字体过小问题。

## 第二层：像素级底图对比度采样

当文字压在图片或渐变遮罩上方时，仅看 CSS \`background-color\` 完全不够。我们直接对渲染出的 PNG 截图按文本边界盒进行采样：

- 计算文字区域底层真实像素的平均亮度与方差；
- 校验 WCAG AA 对比度（大字 \`>= 3.0\`，正文 \`>= 4.5\`）；
- 不达标时自动加强渐变 Scrim 或切换文字色阶。`,

  checklist: `# 开源项目发布前必做的 5 件视觉准备清单

酒香也怕巷子深。一个优秀开源项目上线当天，决定点击率和 Star 转化率的往往是前 3 秒的视觉第一印象。

> [!NOTE]
> 以下清单全部可以通过 \`ads launch-kit .\` 在 10 秒内自动生成并完成像素级审校。

## 1. GitHub Social Preview（1200×630）

仓库链接分享到 X、微信或掘金时会自动抓取这张图。核心要点：==主标题不超过 12 个字==、标出版本号与核心技术栈。

## 2. 一图看懂的系统架构图（1920×1080）

开发者最想在 10 秒内看懂“你的输入是什么、核心引擎做什么、输出交付什么”。使用三层泳道结构最清晰。

## 3. 30 秒有声终端演示短片（MP4 / GIF）

- 展示真实安装命令与运行结果；
- 加上清晰口播字幕与轻柔氛围 BGM；
- 同步生成 9:16 竖屏版本分发至视频号与小红书。`,
};

function escHtml(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function hexToRgb(hex) {
  const clean = (hex || '').replace('#', '').trim();
  const full = clean.length === 3 ? clean.split('').map((c) => c + c).join('') : clean;
  if (full.length !== 6) return [13, 148, 136];
  return [parseInt(full.slice(0, 2), 16), parseInt(full.slice(2, 4), 16), parseInt(full.slice(4, 6), 16)];
}

function rgbToHex([r, g, b]) {
  return '#' + [r, g, b].map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('').toUpperCase();
}

function mixRgb(a, b, ratio) {
  return [a[0] + (b[0] - a[0]) * ratio, a[1] + (b[1] - a[1]) * ratio, a[2] + (b[2] - a[2]) * ratio];
}

function resolvePalette(themeKey, customHex) {
  const base = { ...(WECHAT_THEMES[themeKey] || WECHAT_THEMES.editorial_serif) };
  if (customHex && /^#[0-9a-fA-F]{6}$/.test(customHex)) {
    const rgb = hexToRgb(customHex);
    base.accent = customHex.toUpperCase();
    base.accent_soft = rgbToHex(mixRgb(rgb, [255, 255, 255], 0.92));
    base.accent_border = rgbToHex(mixRgb(rgb, [255, 255, 255], 0.68));
  }
  return base;
}

function formatInlineMd(text, pal) {
  let out = escHtml(text);
  const codes = [];
  out = out.replace(/`([^`]+)`/g, (_, inner) => {
    codes.push(
      `<code style="font-family:Menlo,Consolas,monospace;font-size:13.5px;background:${pal.accent_soft};color:${pal.accent};padding:2px 6px;border-radius:4px;margin:0 2px;">${inner}</code>`
    );
    return `@@CODE${codes.length - 1}@@`;
  });
  out = out.replace(
    /\[([^\]]+)\]\(([^)]+)\)/g,
    `<span style="color:${pal.accent};font-weight:600;border-bottom:1px solid ${pal.accent_border};padding-bottom:1px;">$1</span>`
  );
  out = out.replace(/\*\*([^*]+)\*\*/g, `<strong style="color:${pal.text_primary};font-weight:700;">$1</strong>`);
  out = out.replace(
    /==([^=]+)==/g,
    `<span style="background:${pal.accent_soft};color:${pal.accent};font-weight:600;padding:1px 5px;border-radius:4px;">$1</span>`
  );
  out = out.replace(/\*([^*]+)\*/g, `<em style="color:${pal.text_secondary};font-style:italic;">$1</em>`);
  codes.forEach((c, idx) => {
    out = out.replace(`@@CODE${idx}@@`, c);
  });
  return out;
}

function buildWechatInlineClient(mdText, themeKey, customHex, accountName, author) {
  const pal = resolvePalette(themeKey, customHex);
  const lines = mdText.replace(/\r\n/g, '\n').split('\n');
  let title = '深度长文 · 精选推文';
  let summary = '';
  for (const ln of lines) {
    const s = ln.trim();
    if (s.startsWith('# ') && title === '深度长文 · 精选推文') {
      title = s.slice(2).replace(/[`*_]/g, '').trim();
      continue;
    }
    if (!s || /^(#|>|-|\*|```|\||---|!)/.test(s)) continue;
    const cl = s.replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/[`*_]/g, '').trim();
    if (cl.length >= 12 && !summary) summary = cl.slice(0, 82);
  }
  const plain = mdText.replace(/```[\s\S]*?```/g, '').replace(/[#>*`\[\]()\-|\s]/g, '');
  const chars = plain.length;
  const readMin = Math.max(1, Math.round(chars / 420));
  if (!summary) summary = `${title} —— 系统拆解核心方法与落地实践。`;

  const blocks = [];
  blocks.push(
    `<section style="margin:0 0 24px 0;padding:18px 20px;background:${pal.surface_bg};border-radius:12px;border:1px solid ${pal.border};border-left:4px solid ${pal.accent};">` +
      `<p style="margin:0 0 6px 0;font-size:12px;font-weight:700;letter-spacing:1.2px;color:${pal.accent};text-transform:uppercase;">${escHtml(accountName)} · 约 ${readMin} 分钟阅读 · ${chars} 字</p>` +
      `<p style="margin:0;font-size:14.5px;line-height:1.7;color:${pal.text_secondary};">${escHtml(summary)}</p></section>`
  );

  let h2Count = 0;
  let skippedH1 = false;
  let i = 0;
  while (i < lines.length) {
    const s = lines[i].trim();
    if (!s) {
      i += 1;
      continue;
    }
    if (s.startsWith('```')) {
      const lang = s.slice(3).trim().toUpperCase() || 'CODE';
      const codeLines = [];
      i += 1;
      while (i < lines.length && !lines[i].trim().startsWith('```')) {
        codeLines.push(lines[i]);
        i += 1;
      }
      i += 1;
      blocks.push(
        `<section style="margin:20px 0;border-radius:10px;overflow:hidden;background:${pal.code_bg};">` +
          `<section style="padding:8px 14px;border-bottom:1px solid rgba(255,255,255,0.08);font-family:Menlo,Consolas,monospace;font-size:11px;font-weight:700;letter-spacing:1px;color:${pal.accent};">${escHtml(lang)}</section>` +
          `<pre style="margin:0;padding:14px 16px;overflow-x:auto;font-family:Menlo,Consolas,monospace;font-size:13px;line-height:1.65;color:${pal.code_text};white-space:pre;">${escHtml(codeLines.join('\n'))}</pre></section>`
      );
      continue;
    }
    if (/^[-*_]{3,}$/.test(s)) {
      blocks.push(`<section style="margin:26px 0;text-align:center;"><span style="display:inline-block;width:48px;height:3px;border-radius:99px;background:${pal.accent_border};"></span></section>`);
      i += 1;
      continue;
    }
    if (s.startsWith('# ')) {
      if (!skippedH1) {
        skippedH1 = true;
        blocks.push(
          `<h1 style="margin:6px 0 18px 0;font-family:${pal.heading_font};font-size:23px;font-weight:800;line-height:1.38;color:${pal.text_primary};letter-spacing:-0.3px;">${formatInlineMd(s.slice(2).trim(), pal)}</h1>`
        );
      }
      i += 1;
      continue;
    }
    if (s.startsWith('## ')) {
      h2Count += 1;
      blocks.push(
        `<section style="margin:30px 0 14px 0;padding-bottom:8px;border-bottom:1px solid ${pal.border};">` +
          `<span style="display:inline-block;font-family:Menlo,Consolas,monospace;font-size:12px;font-weight:800;color:#FFFFFF;background:${pal.accent};padding:2px 8px;border-radius:6px;margin-right:8px;vertical-align:middle;">${String(h2Count).padStart(2, '0')}</span>` +
          `<span style="font-family:${pal.heading_font};font-size:18.5px;font-weight:800;color:${pal.text_primary};vertical-align:middle;line-height:1.4;">${formatInlineMd(s.slice(3).trim(), pal)}</span></section>`
      );
      i += 1;
      continue;
    }
    if (s.startsWith('### ')) {
      blocks.push(
        `<h3 style="margin:22px 0 10px 0;padding-left:10px;border-left:3px solid ${pal.accent};font-size:16px;font-weight:700;line-height:1.45;color:${pal.text_primary};">${formatInlineMd(s.slice(4).trim(), pal)}</h3>`
      );
      i += 1;
      continue;
    }
    if (s.startsWith('>')) {
      const qLines = [];
      while (i < lines.length && lines[i].trim().startsWith('>')) {
        qLines.push(lines[i].trim().slice(1).trim());
        i += 1;
      }
      let badge = null;
      const mC = qLines[0]?.match(/^\[!(TIP|NOTE|IMPORTANT|WARNING)\]\s*(.*)$/i);
      if (mC) {
        const lbls = { TIP: '💡 核心要点', NOTE: '📌 补充说明', IMPORTANT: '⚡ 重点结论', WARNING: '⚠️ 避坑提示' };
        badge = lbls[mC[1].toUpperCase()] || '💡 要点';
        const rest = mC[2].trim();
        qLines.splice(0, 1, ...(rest ? [rest] : []));
      }
      const inner = qLines
        .filter(Boolean)
        .map((ql) => `<p style="margin:4px 0;font-size:15px;line-height:1.75;color:${pal.text_secondary};">${formatInlineMd(ql, pal)}</p>`)
        .join('');
      if (badge) {
        blocks.push(
          `<section style="margin:18px 0;padding:15px 18px;border-radius:10px;background:${pal.accent_soft};border:1px solid ${pal.accent_border};"><p style="margin:0 0 6px 0;font-size:13px;font-weight:800;color:${pal.accent};">${badge}</p>${inner}</section>`
        );
      } else {
        blocks.push(
          `<blockquote style="margin:18px 0;padding:14px 18px;background:${pal.surface_bg};border-left:4px solid ${pal.accent};border-radius:0 8px 8px 0;">${inner}</blockquote>`
        );
      }
      continue;
    }
    if (s.includes('|') && i + 1 < lines.length && /^\s*\|?[\s:\-|]+\|?\s*$/.test(lines[i + 1].trim())) {
      const headers = s.replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].includes('|')) {
        rows.push(lines[i].trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim()));
        i += 1;
      }
      const ths = headers
        .map(
          (c) =>
            `<th style="padding:10px 12px;text-align:left;font-size:13.5px;font-weight:700;color:${pal.text_primary};background:${pal.accent_soft};border-bottom:2px solid ${pal.accent_border};">${formatInlineMd(c, pal)}</th>`
        )
        .join('');
      const trs = rows
        .map((row, ri) => {
          const bg = ri % 2 === 0 ? pal.page_bg : pal.surface_bg;
          return `<tr>${row
            .map(
              (c) =>
                `<td style="padding:9px 12px;font-size:13.5px;line-height:1.55;color:${pal.text_secondary};background:${bg};border-bottom:1px solid ${pal.border};">${formatInlineMd(c, pal)}</td>`
            )
            .join('')}</tr>`;
        })
        .join('');
      blocks.push(
        `<section style="margin:20px 0;overflow-x:auto;"><table style="width:100%;border-collapse:collapse;border:1px solid ${pal.border};"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></section>`
      );
      continue;
    }
    if (/^[-*•]\s+/.test(s)) {
      const items = [];
      while (i < lines.length && /^\s*[-*•]\s+/.test(lines[i])) {
        const txt = lines[i].replace(/^\s*[-*•]\s+/, '').trim();
        items.push(`<li style="margin:8px 0;font-size:15.5px;line-height:1.8;color:${pal.text_secondary};">${formatInlineMd(txt, pal)}</li>`);
        i += 1;
      }
      blocks.push(`<ul style="margin:14px 0 18px 0;padding-left:22px;color:${pal.accent};">${items.join('')}</ul>`);
      continue;
    }
    if (/^\d+\.\s+/.test(s)) {
      const items = [];
      while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
        const txt = lines[i].replace(/^\s*\d+\.\s+/, '').trim();
        items.push(`<li style="margin:8px 0;font-size:15.5px;line-height:1.8;color:${pal.text_secondary};">${formatInlineMd(txt, pal)}</li>`);
        i += 1;
      }
      blocks.push(`<ol style="margin:14px 0 18px 0;padding-left:22px;color:${pal.accent};">${items.join('')}</ol>`);
      continue;
    }
    const pLines = [s];
    i += 1;
    while (i < lines.length) {
      const nxt = lines[i].trim();
      if (!nxt || /^(#|>|```|!\[|---|\*\*\*)/.test(nxt) || /^([-*•]|\d+\.)\s+/.test(nxt)) break;
      if (nxt.includes('|') && i + 1 < lines.length && /^\s*\|?[\s:\-|]+\|?\s*$/.test(lines[i + 1].trim())) break;
      pLines.push(nxt);
      i += 1;
    }
    blocks.push(
      `<p style="margin:0 0 16px 0;font-size:15.5px;line-height:1.85;color:${pal.text_secondary};letter-spacing:0.3px;text-align:justify;">${formatInlineMd(pLines.join(' '), pal)}</p>`
    );
  }

  blocks.push(
    `<section style="margin:34px 0 8px 0;padding:18px 20px;border-radius:12px;background:${pal.surface_bg};border:1px solid ${pal.border};text-align:center;">` +
      `<p style="margin:0 0 6px 0;font-size:14px;font-weight:800;color:${pal.text_primary};">${escHtml(accountName)}</p>` +
      `<p style="margin:0;font-size:12.5px;line-height:1.6;color:${pal.text_muted};">作者：${escHtml(author)} · 欢迎点个「赞」与「在看」，或转发给正在做设计/效率自动化的朋友。</p></section>`
  );

  const inlineHtml = `<section style="max-width:677px;margin:0 auto;padding:24px 20px 32px 20px;background:${pal.page_bg};font-family:${pal.body_font};color:${pal.text_primary};word-break:break-word;box-sizing:border-box;">${blocks.join('\n')}</section>`;
  const coverSlots = {
    eyebrow: `${accountName.slice(0, 18)} · 深度推文`,
    issue: `约 ${readMin} 分钟阅读`,
    headline: title.slice(0, 28),
    subheadline: summary.slice(0, 56),
    account: accountName.slice(0, 22),
    'read-time': `${chars} 字 · ${readMin} 分钟`,
    'badge-kicker': 'WECHAT HEADLINE',
    'badge-metric': `${readMin} min`,
    'badge-desc': summary.slice(0, 40),
    'badge-tag': '2.35:1 COVER',
  };
  return { inlineHtml, coverSlots, title, chars, readMin };
}

function renderLivePreview() {
  const md = $('#wcMarkdownInput')?.value || '';
  const theme = $('#wcThemeSelect')?.value || 'editorial_serif';
  const useCustomHex = Boolean($('#wcCustomHexToggle')?.checked);
  const customHex = useCustomHex ? ($('#wcHexInput')?.value || '') : null;
  const account = ($('#wcAccountInput')?.value || 'AI Design Skills').trim();
  const author = ($('#wcAuthorInput')?.value || '编辑部').trim();

  const res = buildWechatInlineClient(md, theme, customHex, account, author);
  _latestInlineHtml = res.inlineHtml;
  _latestCoverSlots = res.coverSlots;
  const host = $('#wcPhoneCanvas');
  if (host) host.innerHTML = res.inlineHtml;
  if ($('#wcStatsBadge')) $('#wcStatsBadge').textContent = `${res.chars} 字 · 约 ${res.readMin} 分钟`;
}

async function copyRichHtmlToWechat() {
  if (!_latestInlineHtml) return;
  try {
    if (navigator.clipboard && window.ClipboardItem) {
      const htmlBlob = new Blob([_latestInlineHtml], { type: 'text/html' });
      const textBlob = new Blob([$('#wcPhoneCanvas')?.innerText || ''], { type: 'text/plain' });
      await navigator.clipboard.write([new ClipboardItem({ 'text/html': htmlBlob, 'text/plain': textBlob })]);
      showToast('✅ 已复制富文本！直接到微信公众号后台 Ctrl/⌘+V 粘贴即可保留全部样式');
      return;
    }
  } catch (_) {}

  // Universal Selection + execCommand fallback
  const host = $('#wcPhoneCanvas');
  if (!host) return;
  const range = document.createRange();
  range.selectNodeContents(host);
  const sel = window.getSelection();
  sel.removeAllRanges();
  sel.addRange(range);
  document.execCommand('copy');
  sel.removeAllRanges();
  showToast('✅ 已复制富文本！直接粘贴进微信公众号编辑器即可');
}

async function handleExportWechatKit() {
  const md = ($('#wcMarkdownInput')?.value || '').trim();
  if (!md) return showToast('请先输入 Markdown 推文内容');
  const theme = $('#wcThemeSelect')?.value || 'editorial_serif';
  const useCustomHex = Boolean($('#wcCustomHexToggle')?.checked);
  const customHex = useCustomHex ? ($('#wcHexInput')?.value || null) : null;
  const account = ($('#wcAccountInput')?.value || 'AI Design Skills').trim();
  const author = ($('#wcAuthorInput')?.value || '编辑部').trim();

  if (!state.isLocalStudio) {
    const cmd = `ads wechat ./article.md --theme ${theme}${customHex ? ` --hex "${customHex}"` : ''} --account "${account}"`;
    navigator.clipboard?.writeText(cmd);
    showToast('静态游乐场已支持一键复制富文本；已复制本地导出 750px 长图与 2.35:1 封面命令');
    return;
  }

  const btn = $('#wcExportKitBtn');
  if (btn) btn.disabled = true;
  showToast('🎨 正在本地渲染 750px 手机一图流长图 + 2.35:1 头条封面...');
  try {
    const resp = await fetch('/api/wechat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        markdown: md,
        theme,
        hex_color: customHex,
        account_name: account,
        author,
        export_long_img: true,
        export_cover: true,
        scale: 2.0,
      }),
    });
    const data = await resp.json();
    if (!resp.ok || data.error) throw new Error(data.error || `HTTP ${resp.status}`);
    const outBox = $('#wcExportsBar');
    if (outBox) {
      outBox.style.display = 'flex';
      outBox.innerHTML = `
        <span style="font-size:12px;color:var(--accent);font-weight:700;">✅ 导出成功：</span>
        ${data.urls?.cover_235_png ? `<a class="lk-mini-link" href="${escHtml(data.urls.cover_235_png)}" target="_blank" download>🖼️ 下载 2.35:1 头条封面 PNG</a>` : ''}
        ${data.urls?.long_image_png ? `<a class="lk-mini-link" href="${escHtml(data.urls.long_image_png)}" target="_blank" download>📱 下载 750px 手机长图 PNG</a>` : ''}
        ${data.urls?.inline_html ? `<a class="lk-mini-link" href="${escHtml(data.urls.inline_html)}" target="_blank" download>📄 行内 HTML 源码</a>` : ''}
      `;
    }
    showToast('✅ 750px 手机长图与 2.35:1 头条封面已生成！');
  } catch (err) {
    showToast(`导出失败：${err.message}`);
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function sendWechatCoverToStudio() {
  if (!_tabSwitcher) return;
  const tplFile = 'wechat_cover_master.html';
  const meta = state.templatesRegistry.find((t) => (t.filename || t.file) === tplFile);
  state.template = tplFile;
  state.activeTemplateMeta = meta || null;
  state.width = 900;
  state.height = 383;
  state.ratioLabel = '2.35:1';
  $$('#templateList .tpl-btn').forEach((b) => b.classList.toggle('active', b.dataset.tpl === tplFile));
  _tabSwitcher('studio');
  await loadTemplateIntoStage();
  setTimeout(() => {
    if (_latestCoverSlots) applySlotsPatchToIframe(_latestCoverSlots);
    showToast('已将 2.35:1 公众号头条封面载入 Studio 画布，可双击微调并导出 @2x PNG');
  }, 180);
}

export function initWechatPanel() {
  if (_initialized) {
    renderLivePreview();
    return;
  }
  _initialized = true;

  if ($('#wcMarkdownInput') && !$('#wcMarkdownInput').value.trim()) {
    $('#wcMarkdownInput').value = SAMPLE_ARTICLES.launch;
  }

  ['#wcMarkdownInput', '#wcThemeSelect', '#wcCustomHexToggle', '#wcHexInput', '#wcAccountInput', '#wcAuthorInput'].forEach((sel) => {
    const el = $(sel);
    if (!el) return;
    el.addEventListener('input', renderLivePreview);
    el.addEventListener('change', renderLivePreview);
  });

  $$('.wc-sample-chip').forEach((chip) => {
    chip.onclick = () => {
      const key = chip.dataset.sample;
      if (SAMPLE_ARTICLES[key] && $('#wcMarkdownInput')) {
        $('#wcMarkdownInput').value = SAMPLE_ARTICLES[key];
        renderLivePreview();
      }
    };
  });

  $('#wcCopyRichBtn')?.addEventListener('click', copyRichHtmlToWechat);
  $('#wcExportKitBtn')?.addEventListener('click', handleExportWechatKit);
  $('#wcEditCoverBtn')?.addEventListener('click', sendWechatCoverToStudio);

  renderLivePreview();
}
