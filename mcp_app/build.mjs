import { build } from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const outHtmlPath = path.resolve(__dirname, '../packages/design_core/ui/studio_app.html');
fs.mkdirSync(path.dirname(outHtmlPath), { recursive: true });

const result = await build({
  entryPoints: [path.resolve(__dirname, 'src/app.ts')],
  bundle: true,
  minify: true,
  format: 'iife',
  target: ['es2022'],
  write: false,
});

const bundledJs = result.outputFiles[0].text;

const html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Design Studio — AI Design Skills MCP App</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%;
      height: 100%;
      min-height: 520px;
      background: var(--color-background-primary, #0B1120);
      color: var(--color-text-primary, #F8FAFC);
      font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, 'Inter', 'PingFang SC', sans-serif);
      font-size: 13px;
      overflow: hidden;
    }
    .app-shell {
      display: grid;
      grid-template-rows: auto 1fr auto;
      height: 100%;
      width: 100%;
    }
    .bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
      padding: 8px 10px;
      background: var(--color-background-secondary, #111827);
      border-bottom: 1px solid var(--color-border-primary, rgba(148, 163, 184, 0.2));
    }
    .bar select, .bar input[type="color"] {
      background: var(--color-background-primary, #0B1120);
      color: var(--color-text-primary, #F8FAFC);
      border: 1px solid var(--color-border-primary, rgba(148, 163, 184, 0.25));
      border-radius: 6px;
      padding: 4px 8px;
      font-size: 12px;
      height: 28px;
    }
    .bar input[type="color"] { width: 32px; padding: 2px; cursor: pointer; }
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      height: 28px;
      padding: 0 9px;
      border-radius: 6px;
      border: 1px solid var(--color-border-primary, rgba(148, 163, 184, 0.25));
      background: var(--color-background-tertiary, #1E293B);
      color: var(--color-text-primary, #F8FAFC);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
    }
    .btn:hover { filter: brightness(1.12); }
    .btn.primary {
      background: #0284C7;
      border-color: #38BDF8;
      color: #FFFFFF;
    }
    .btn.active {
      border-color: #38BDF8;
      background: rgba(56, 189, 248, 0.18);
      color: #38BDF8;
    }
    .main-area {
      display: flex;
      min-height: 0;
      position: relative;
      overflow: hidden;
    }
    .stage-wrap {
      flex: 1;
      display: grid;
      place-items: center;
      padding: 12px;
      overflow: hidden;
      background: radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.08), transparent 55%);
    }
    .stage-shell {
      position: relative;
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 18px 46px rgba(0, 0, 0, 0.48), 0 0 0 1px rgba(148, 163, 184, 0.22);
    }
    #previewFrame {
      display: block;
      border: none;
      transform-origin: top left;
      background: #070B14;
    }
    .safe-guides {
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 10;
    }
    .safe-guides::after {
      content: '6% SAFE MARGIN';
      position: absolute;
      left: var(--gx, 6%);
      right: var(--gx, 6%);
      top: var(--gy, 6%);
      bottom: var(--gy, 6%);
      border: 1.5px dashed rgba(56, 189, 248, 0.9);
      font-size: 10px;
      font-weight: 700;
      color: #38BDF8;
      padding: 3px 6px;
    }
    .slots-drawer {
      width: 0;
      overflow: hidden;
      background: var(--color-background-secondary, #111827);
      border-left: 1px solid var(--color-border-primary, rgba(148, 163, 184, 0.2));
      transition: width 160ms ease;
      display: flex;
      flex-direction: column;
    }
    .slots-drawer.open { width: 250px; padding: 10px; overflow-y: auto; gap: 8px; }
    .slot-field { display: flex; flex-direction: column; gap: 4px; font-size: 11px; color: var(--color-text-secondary, #94A3B8); }
    .slot-field input, .slot-field textarea {
      background: var(--color-background-primary, #0B1120);
      color: var(--color-text-primary, #F8FAFC);
      border: 1px solid var(--color-border-primary, rgba(148, 163, 184, 0.25));
      border-radius: 6px;
      padding: 5px 7px;
      font-size: 12px;
      font-family: inherit;
    }
    .footer-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 7px 10px;
      background: var(--color-background-secondary, #111827);
      border-top: 1px solid var(--color-border-primary, rgba(148, 163, 184, 0.2));
    }
    .status-group { display: flex; align-items: center; gap: 8px; min-width: 0; flex: 1; }
    .badge {
      padding: 2px 7px;
      border-radius: 999px;
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.05em;
      background: rgba(148, 163, 184, 0.2);
      color: #CBD5E1;
    }
    .badge.pass { background: rgba(52, 211, 153, 0.2); color: #34D399; }
    .badge.fail { background: rgba(248, 113, 113, 0.2); color: #F87171; }
    .badge.busy { background: rgba(56, 189, 248, 0.2); color: #38BDF8; }
    #statusText { font-size: 11px; color: var(--color-text-secondary, #94A3B8); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .actions-group { display: flex; align-items: center; gap: 5px; }
  </style>
</head>
<body>
  <div class="app-shell">
    <div class="bar">
      <select id="tplSelect" title="Master Template"></select>
      <select id="brandSelect" title="Brand Token"></select>
      <input type="color" id="hexInput" value="#0D9488" title="Anchor Hex Color" />
      <select id="modeSelect" title="Theme Mode">
        <option value="dark">Dark</option>
        <option value="light">Light</option>
      </select>
      <button class="btn" id="synthBtn">🎨 Brand</button>
      <button class="btn" id="guidesBtn">⊞ 6%</button>
      <button class="btn" id="slotsToggleBtn">✎ Slots (<span id="slotCount">0</span>)</button>
    </div>

    <div class="main-area">
      <div class="stage-wrap" id="stageWrap">
        <div class="stage-shell" id="stageShell">
          <iframe id="previewFrame" title="Live Design Studio"></iframe>
          <div class="safe-guides" id="safeGuides" style="display:none;"></div>
        </div>
      </div>
      <aside class="slots-drawer" id="slotsDrawer">
        <div style="font-size:11px;font-weight:700;margin-bottom:4px;">LIVE COPY SLOTS</div>
        <div id="slotsHost" style="display:flex;flex-direction:column;gap:8px;"></div>
      </aside>
    </div>

    <div class="footer-bar">
      <div class="status-group">
        <span class="badge idle" id="statusBadge">READY</span>
        <span id="statusText">Connected to ai-design-skills MCP Server</span>
      </div>
      <div class="actions-group">
        <button class="btn" id="auditBtn">🔍 Audit</button>
        <button class="btn" id="fixBtn">✨ Auto-Fix</button>
        <button class="btn primary" id="pngBtn">PNG</button>
        <button class="btn" id="pdfBtn">PDF</button>
        <button class="btn" id="pptxBtn">PPTX</button>
        <button class="btn" id="sendChatBtn" style="display:none;">↗ Chat</button>
      </div>
    </div>
  </div>
  <script>${bundledJs}</script>
</body>
</html>
`;

fs.writeFileSync(outHtmlPath, html, 'utf-8');
const kb = (Buffer.byteLength(html, 'utf-8') / 1024).toFixed(1);
console.log(`Built single-file MCP App: ${outHtmlPath} (${kb} KiB)`);
