import {
  App,
  applyDocumentTheme,
  applyHostStyleVariables,
} from '@modelcontextprotocol/ext-apps';

type TemplateEntry = {
  id: string;
  file: string;
  title: string;
  width: number;
  height: number;
  ratio: string;
  slides?: number[] | null;
};

type BrandEntry = {
  id: string;
  name: string;
  mode: string;
};

type StudioInitPayload = {
  template: string;
  brand: string;
  slide: number;
  templates: TemplateEntry[];
  brands: BrandEntry[];
};

const app = new App({ name: 'Design Studio', version: '2.0.0' }, {});

const state = {
  template: 'poster_hero_composite.html',
  brand: 'default_tech',
  slide: 1,
  width: 1920,
  height: 1080,
  templates: [] as TemplateEntry[],
  brands: [] as BrandEntry[],
  customTokens: null as Record<string, any> | null,
  showGuides: false,
  canMessage: false,
  lastExportPath: '' as string,
};

const $ = <T extends HTMLElement = HTMLElement>(sel: string) =>
  document.querySelector(sel) as T | null;

function setStatus(text: string, tone: 'idle' | 'pass' | 'fail' | 'busy' = 'idle') {
  const badge = $('#statusBadge');
  const msg = $('#statusText');
  if (badge) {
    badge.className = `badge ${tone}`;
    badge.textContent = tone === 'busy' ? 'WORKING' : tone.toUpperCase();
  }
  if (msg) msg.textContent = text;
}

function parseToolJson(result: any): any {
  if (!result) return null;
  if (result.structuredContent) return result.structuredContent;
  const firstText = result.content?.find?.((c: any) => c.type === 'text')?.text;
  if (typeof firstText === 'string') {
    try {
      return JSON.parse(firstText);
    } catch {
      return { text: firstText };
    }
  }
  return null;
}

function fitPreview() {
  const wrap = $('#stageWrap');
  const shell = $('#stageShell');
  const iframe = $('#previewFrame') as HTMLIFrameElement | null;
  if (!wrap || !shell || !iframe) return;
  const availW = Math.max(220, wrap.clientWidth - 24);
  const availH = Math.max(160, wrap.clientHeight - 24);
  const scale = Math.min(availW / state.width, availH / state.height, 1);
  shell.style.width = `${Math.round(state.width * scale)}px`;
  shell.style.height = `${Math.round(state.height * scale)}px`;
  iframe.style.width = `${state.width}px`;
  iframe.style.height = `${state.height}px`;
  iframe.style.transform = `scale(${scale.toFixed(4)})`;

  const overlay = $('#safeGuides');
  if (overlay) {
    overlay.style.display = state.showGuides ? 'block' : 'none';
    const margin = Math.min(state.width, state.height) * 0.06;
    overlay.style.setProperty('--gx', `${((margin / state.width) * 100).toFixed(2)}%`);
    overlay.style.setProperty('--gy', `${((margin / state.height) * 100).toFixed(2)}%`);
  }
}

function serializeIframeHtml(): string {
  const iframe = $('#previewFrame') as HTMLIFrameElement | null;
  const doc = iframe?.contentDocument;
  if (!doc) return '';
  return '<!DOCTYPE html>\n' + doc.documentElement.outerHTML;
}

function rebuildSlots() {
  const iframe = $('#previewFrame') as HTMLIFrameElement | null;
  const doc = iframe?.contentDocument;
  const host = $('#slotsHost');
  const count = $('#slotCount');
  if (!doc || !host) return;

  const scope = doc.querySelector('.slide-page.is-active') || doc.body;
  const els = Array.from(scope.querySelectorAll('[data-slot]')).filter((el) => {
    if (['IMG', 'SVG', 'VIDEO', 'CANVAS'].includes(el.tagName)) return false;
    if (el.querySelector('[data-slot]')) return false;
    const slot = el.getAttribute('data-slot') || '';
    if (['hero-canvas', 'safe-zone-stage', 'hero-image', 'cover-hero-image'].includes(slot)) return false;
    return (el.textContent || '').trim().length > 0;
  });

  if (count) count.textContent = `${els.length}`;
  host.innerHTML = '';

  els.forEach((el) => {
    const key = el.getAttribute('data-slot') || '';
    const val = (el.textContent || '').trim().replace(/\s+/g, ' ');
    const wrap = document.createElement('label');
    wrap.className = 'slot-field';
    const cap = document.createElement('span');
    cap.textContent = key;
    const inp = document.createElement(val.length > 42 ? 'textarea' : 'input') as HTMLInputElement | HTMLTextAreaElement;
    if (inp instanceof HTMLInputElement) inp.type = 'text';
    else inp.rows = 2;
    inp.value = val;
    inp.oninput = () => {
      const span = el.querySelector('span:not(.icon-slot)');
      if (span && el.querySelector('svg')) span.textContent = inp.value;
      else el.textContent = inp.value;
    };
    wrap.appendChild(cap);
    wrap.appendChild(inp);
    host.appendChild(wrap);
  });
}

function renderHtmlInIframe(html: string, brandTokens?: Record<string, any> | null) {
  const iframe = $('#previewFrame') as HTMLIFrameElement | null;
  if (!iframe) return;
  iframe.onload = () => {
    if (brandTokens) {
      const win = iframe.contentWindow as any;
      const vars = brandTokens.css_variables || brandTokens;
      if (win && typeof win.applyBrandTokens === 'function') {
        win.applyBrandTokens(vars);
      } else if (win?.document?.documentElement) {
        Object.entries(vars).forEach(([k, v]) => {
          if (k.startsWith('--')) win.document.documentElement.style.setProperty(k, String(v));
        });
      }
    }
    rebuildSlots();
    fitPreview();
  };
  iframe.srcdoc = html;
}

async function loadCurrentTemplate() {
  setStatus(`Loading ${state.template}...`, 'busy');
  try {
    const res = await app.callServerTool({
      name: 'app_load_template',
      arguments: {
        template: state.template,
        brand: state.brand === '__custom__' ? 'default_tech' : state.brand,
        slide: state.slide,
      },
    });
    const data = parseToolJson(res);
    if (!data?.html) {
      setStatus('Failed to load template HTML.', 'fail');
      return;
    }
    state.width = Number(data.width || 1920);
    state.height = Number(data.height || 1080);
    const tokens = state.brand === '__custom__' && state.customTokens ? state.customTokens : data.brand_tokens;
    renderHtmlInIframe(data.html, tokens);
    setStatus(`${state.template} · ${state.width}×${state.height}`, 'idle');
  } catch (err: any) {
    setStatus(`Load error: ${err?.message || err}`, 'fail');
  }
}

function populateSelectors() {
  const tplSel = $('#tplSelect') as HTMLSelectElement | null;
  if (tplSel && state.templates.length) {
    tplSel.innerHTML = state.templates
      .map((t) => `<option value="${t.file}" ${t.file === state.template ? 'selected' : ''}>${t.title} (${t.ratio})</option>`)
      .join('');
  }
  const brSel = $('#brandSelect') as HTMLSelectElement | null;
  if (brSel && state.brands.length) {
    const opts = state.brands.map(
      (b) => `<option value="${b.id}" ${b.id === state.brand ? 'selected' : ''}>${b.id} (${b.mode})</option>`
    );
    if (state.customTokens) {
      opts.push(`<option value="__custom__" ${state.brand === '__custom__' ? 'selected' : ''}>${state.customTokens.name || 'custom'}</option>`);
    }
    brSel.innerHTML = opts.join('');
  }
}

async function runAudit(autoFix: boolean) {
  const html = serializeIframeHtml();
  if (!html) return;
  setStatus(autoFix ? 'Running Playwright Auto-Fix...' : 'Running Playwright DOM + Pixel Audit...', 'busy');
  try {
    const res = await app.callServerTool({
      name: 'app_run_audit',
      arguments: {
        html,
        width: state.width,
        height: state.height,
        auto_fix: autoFix,
      },
    });
    const data = parseToolJson(res);
    if (!data) {
      setStatus('Empty audit response', 'fail');
      return;
    }
    if (autoFix && data.healed_html) {
      renderHtmlInIframe(data.healed_html, null);
    }
    const status = data.overall_status === 'PASS' ? 'pass' : 'fail';
    const af = data.auto_fix ? ` · Auto-Fix ${data.auto_fix.initial_errors}→${data.auto_fix.final_errors}` : '';
    setStatus(`Audit ${data.overall_status}: ${data.total_errors} errors, ${data.total_warnings} warnings${af}`, status);
  } catch (err: any) {
    setStatus(`Audit failed: ${err?.message || err}`, 'fail');
  }
}

async function runSynthesizeBrand() {
  const hex = ($('#hexInput') as HTMLInputElement | null)?.value || '#0D9488';
  const mode = ($('#modeSelect') as HTMLSelectElement | null)?.value || 'dark';
  setStatus(`Synthesizing 96-var WCAG brand from ${hex}...`, 'busy');
  try {
    const res = await app.callServerTool({
      name: 'app_synthesize_brand',
      arguments: { name: `studio_${hex.replace('#', '').toLowerCase()}`, hex_color: hex, mode },
    });
    const data = parseToolJson(res);
    if (!data?.tokens) {
      setStatus('Brand synthesis returned no tokens', 'fail');
      return;
    }
    state.customTokens = data.tokens;
    state.brand = '__custom__';
    populateSelectors();
    const iframe = $('#previewFrame') as HTMLIFrameElement | null;
    const win = iframe?.contentWindow as any;
    const vars = data.tokens.css_variables || {};
    if (win && typeof win.applyBrandTokens === 'function') {
      win.applyBrandTokens(vars);
    }
    setStatus(`Synthesized ${data.css_variable_count || 96}-var WCAG AA brand (${hex})`, 'pass');
  } catch (err: any) {
    setStatus(`Brand synth error: ${err?.message || err}`, 'fail');
  }
}

async function runExport(format: 'png' | 'pdf' | 'pptx') {
  const html = serializeIframeHtml();
  if (!html) return;
  setStatus(`Exporting ${format.toUpperCase()}...`, 'busy');
  try {
    const res = await app.callServerTool({
      name: 'app_export_artifact',
      arguments: {
        html,
        template: state.template,
        width: state.width,
        height: state.height,
        format,
      },
    });
    const data = parseToolJson(res);
    if (!data?.path) {
      setStatus(`Export failed: ${data?.error || 'unknown'}`, 'fail');
      return;
    }
    state.lastExportPath = data.path;
    setStatus(`Exported ${format.toUpperCase()} → ${data.filename}`, 'pass');
    // Best-effort Antigravity extension: open exported file in aux pane if supported
    if (data.uri && (format === 'png' || format === 'pdf')) {
      try {
        await (app as any).request(
          { method: 'com.google.antigravity/toggle-aux-pane', params: { tabType: 'fileView', uri: data.uri } },
          { parse: (x: any) => x }
        );
      } catch {
        // Ignore on hosts that don't implement toggle-aux-pane
      }
    }
  } catch (err: any) {
    setStatus(`Export error: ${err?.message || err}`, 'fail');
  }
}

function wireUi() {
  ($('#tplSelect') as HTMLSelectElement | null)?.addEventListener('change', (e) => {
    state.template = (e.target as HTMLSelectElement).value;
    state.slide = 1;
    loadCurrentTemplate();
  });
  ($('#brandSelect') as HTMLSelectElement | null)?.addEventListener('change', (e) => {
    state.brand = (e.target as HTMLSelectElement).value;
    loadCurrentTemplate();
  });
  $('#synthBtn')?.addEventListener('click', runSynthesizeBrand);
  $('#guidesBtn')?.addEventListener('click', () => {
    state.showGuides = !state.showGuides;
    $('#guidesBtn')?.classList.toggle('active', state.showGuides);
    fitPreview();
  });
  $('#auditBtn')?.addEventListener('click', () => runAudit(false));
  $('#fixBtn')?.addEventListener('click', () => runAudit(true));
  $('#pngBtn')?.addEventListener('click', () => runExport('png'));
  $('#pdfBtn')?.addEventListener('click', () => runExport('pdf'));
  $('#pptxBtn')?.addEventListener('click', () => runExport('pptx'));
  $('#slotsToggleBtn')?.addEventListener('click', () => {
    $('#slotsDrawer')?.classList.toggle('open');
    requestAnimationFrame(fitPreview);
  });
  $('#sendChatBtn')?.addEventListener('click', async () => {
    if (!state.canMessage) return;
    const summary = `Design Studio snapshot: template=${state.template}, brand=${state.brand}, size=${state.width}x${state.height}` +
      (state.lastExportPath ? `, exported=${state.lastExportPath}` : '');
    await app.sendMessage({ role: 'user', content: [{ type: 'text', text: summary }] });
    setStatus('Sent design context to chat', 'pass');
  });

  const wrap = $('#stageWrap');
  if (wrap) {
    let raf: number | null = null;
    new ResizeObserver(() => {
      if (raf) cancelAnimationFrame(raf);
      raf = requestAnimationFrame(fitPreview);
    }).observe(wrap);
  }
}

function applyInitPayload(payload: StudioInitPayload | null) {
  if (!payload) return;
  if (payload.templates?.length) state.templates = payload.templates;
  if (payload.brands?.length) state.brands = payload.brands;
  if (payload.template) state.template = payload.template;
  if (payload.brand) state.brand = payload.brand;
  if (payload.slide) state.slide = Number(payload.slide) || 1;
  populateSelectors();
  loadCurrentTemplate();
}

// Register handlers BEFORE app.connect() per SEP-1865 lifecycle
app.ontoolinput = ({ arguments: args }: any) => {
  setStatus(`Opening Design Studio (${args?.template || 'default'})...`, 'busy');
};

app.ontoolresult = (result: any) => {
  const data = parseToolJson(result);
  applyInitPayload(data);
};

app.onhostcontextchanged = (ctx: any) => {
  if (ctx?.theme) applyDocumentTheme(ctx.theme);
  if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
};

async function boot() {
  wireUi();
  await app.connect();
  const ctx = app.getHostContext();
  if (ctx?.theme) applyDocumentTheme(ctx.theme);
  if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);

  const caps = app.getHostCapabilities() as any;
  state.canMessage = Boolean(caps?.message);
  const sendBtn = $('#sendChatBtn');
  if (sendBtn) sendBtn.style.display = state.canMessage ? 'inline-flex' : 'none';
}

boot().catch((err) => setStatus(`MCP App connect error: ${err?.message || err}`, 'fail'));
