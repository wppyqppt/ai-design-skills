/* ============================================================================
   Audit, Auto-Fix Self-Healing & Multi-Format Export Controller
   - Reuses SSOT `./js/audit.js` + `./js/autofix.js` in Static Playground Mode
   - Calls in-process BrowserPool APIs (`/api/audit`, `/api/export`) in Local Mode
   ============================================================================ */

import { $, detectBackend, pushSnapshot, setBusy, showToast, state } from './state.js';
import {
  buildDynamicSlotsPanel,
  enableCanvasInlineEditing,
  getActiveTemplateMeta,
  highlightElementInCanvas,
  restoreHtmlIntoIframe,
  serializeCurrentIframeHtml,
} from './stage.js';

let _auditSrcCache = null;
let _autofixSrcCache = null;

async function loadJsAsset(path, cacheRef) {
  if (cacheRef.value !== null) return cacheRef.value;
  try {
    const resp = await fetch(path, { cache: 'no-store' });
    if (resp.ok) {
      cacheRef.value = await resp.text();
      return cacheRef.value;
    }
  } catch (_) {}
  cacheRef.value = '';
  return '';
}

const _auditBox = { value: null };
const _autofixBox = { value: null };

export async function runSharedIframeAudit() {
  const win = $('#previewFrame')?.contentWindow;
  if (!win) return null;
  const src = await loadJsAsset('./js/audit.js', _auditBox);
  if (!src) return null;
  try {
    const fn = win.eval(`(${src})`);
    const rep = fn({
      safeMarginPct: 6.0,
      viewportW: state.width,
      viewportH: state.height,
      networkStatusMap: {},
    });
    return {
      status: rep.status,
      summary: rep.summary,
      errors: rep.errors || [],
      warnings: rep.warnings || [],
      sfx_cues: state.template === 'motion_showreel_master.html' ? state.activeTimelineSpec?.sfx_cues || [] : [],
      note: '共享 design_core/js/audit.js 同源实时质检',
    };
  } catch (err) {
    console.warn('Shared audit.js failed:', err);
    return null;
  }
}

export function renderAuditPanel(rep) {
  state.lastAuditReport = rep;
  const badge = $('#auditStatusBadge');
  badge.className = `status-badge ${rep.status === 'PASS' ? 'pass' : 'fail'}`;
  badge.textContent = rep.status;

  const s = rep.summary || {};
  const af = rep.auto_fix;
  const afNote = af
    ? ` · Auto-Fix: ${af.initial_errors}→${af.final_errors} err (${af.rounds_executed}轮)`
    : '';
  $('#auditStatsText').textContent =
    `${rep.note || ''} · Errors: ${s.error_count ?? 0} · Warnings: ${s.warning_count ?? 0}` +
    (s.checked_text_elements !== undefined
      ? ` · ${s.checked_images ?? 0} imgs / ${s.checked_text_elements} texts`
      : '') +
    afNote;

  const list = $('#auditList');
  list.innerHTML = '';

  const appendRow = (cls, code, msg, selector) => {
    const row = document.createElement('div');
    row.className = `audit-item ${cls}${selector ? ' is-clickable' : ''}`;
    if (selector) {
      row.title = `点击在画布中高亮定位 ${selector}`;
      row.onclick = () => highlightElementInCanvas(selector);
    }
    row.innerHTML = `<code>${code}</code><span>${msg}${selector ? ` <em class="audit-sel">${selector}</em>` : ''}</span>`;
    list.appendChild(row);
  };

  if (af && Array.isArray(af.trace) && af.trace.length > 0) {
    const totalActions = af.trace.reduce((acc, r) => acc + (r.actions_applied?.length || 0), 0);
    appendRow(
      'fix',
      'AUTO-FIX',
      `已自动执行 ${af.rounds_executed} 轮修复（${totalActions} 项调整），错误数 ${af.initial_errors} → ${af.final_errors}，按 ⌘Z 可随时撤销。`,
      null
    );
  }

  (rep.errors || []).forEach((e) => appendRow('err', e.code, e.message, e.selector));
  (rep.warnings || []).forEach((w) => appendRow('warn', w.code, w.message, w.selector));

  if ((rep.sfx_cues || []).length > 0) {
    const cueStr = rep.sfx_cues.map((c) => `${c.t}s [${c.type}]`).join('  →  ');
    appendRow('', 'SFX CUES', cueStr, null);
  }

  if (!list.children.length) {
    const ok = document.createElement('div');
    ok.className = 'audit-item';
    ok.style.borderLeftColor = 'var(--success)';
    ok.innerHTML = `<code>ALL CLEAR</code><span>0 破图、0 溢出、安全边距、像素对比度与 Refactoring UI 规则全部通过。</span>`;
    list.appendChild(ok);
  }
}

export async function handleRunAudit() {
  const meta = getActiveTemplateMeta();
  const isMotion = meta ? Boolean(meta.is_motion) : state.template === 'motion_showreel_master.html';
  if (state.isLocalStudio) {
    setBusy(true, '正在通过本地 BrowserPool 执行 DOM + 像素质检...');
    try {
      const resp = await fetch('/api/audit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          html: serializeCurrentIframeHtml(),
          template: state.template,
          width: state.width,
          height: state.height,
          is_motion: isMotion,
        }),
      });
      if (resp.ok) {
        const data = await resp.json();
        const run0 = data.runs ? data.runs[0] : data;
        renderAuditPanel({
          status: data.overall_status || run0.status,
          summary: run0.summary || { error_count: data.total_errors, warning_count: data.total_warnings },
          errors: run0.errors || [],
          warnings: run0.warnings || [],
          sfx_cues: isMotion ? state.activeTimelineSpec?.sfx_cues || [] : [],
          note: '本地 Playwright + 像素级质检',
        });
        showToast(`Playwright 质检完成：${data.overall_status}`);
        detectBackend();
        return;
      }
    } catch (_) {
    } finally {
      setBusy(false);
    }
  }

  const rep = await runSharedIframeAudit();
  if (rep) {
    renderAuditPanel(rep);
    showToast(`实时 DOM 质检完成：${rep.status}`);
  }
}

/* ---------- M10: One-Click Auto-Fix (Works in BOTH Local Studio & Static Playground!) ---------- */
export async function handleAutoFix() {
  const currentHtml = serializeCurrentIframeHtml();
  if (!currentHtml) return;

  if (state.isLocalStudio) {
    setBusy(true, '✨ 正在执行本地 Playwright 多轮像素级 Auto-Fix 自愈...');
    try {
      const resp = await fetch('/api/audit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          html: currentHtml,
          template: state.template,
          width: state.width,
          height: state.height,
          auto_fix: true,
          max_fix_rounds: 4,
        }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        showToast(`自愈失败：${data.error || '未知错误'}`);
        return;
      }
      const run0 = data.runs ? data.runs[0] : data;
      if (data.healed_html && run0.auto_fix?.rounds_executed > 0) {
        pushSnapshot(currentHtml);
        restoreHtmlIntoIframe(data.healed_html);
      }
      renderAuditPanel({
        status: data.overall_status || run0.status,
        summary: run0.summary,
        errors: run0.errors || [],
        warnings: run0.warnings || [],
        auto_fix: run0.auto_fix,
        note: '本地 Playwright Auto-Fix 自愈闭环',
      });
      showToast(
        run0.auto_fix?.rounds_executed > 0
          ? `✨ 自愈完成：${run0.auto_fix.initial_errors} → ${run0.auto_fix.final_errors} 错误`
          : '✅ 当前画布已是 0 错误健康状态，无需修复'
      );
      detectBackend();
      return;
    } catch (err) {
      showToast(`自愈请求失败：${err.message}`);
      return;
    } finally {
      setBusy(false);
    }
  }

  // Static Playground in-iframe Auto-Fix using SSOT audit.js + autofix.js!
  const win = $('#previewFrame')?.contentWindow;
  if (!win) return;
  const autofixSrc = await loadJsAsset('./js/autofix.js', _autofixBox);
  if (!autofixSrc) return showToast('未加载到 autofix.js 引擎');

  const initialRep = await runSharedIframeAudit();
  if (!initialRep) return;
  const actionable = [...initialRep.errors, ...initialRep.warnings];
  if (!actionable.length) {
    renderAuditPanel(initialRep);
    return showToast('✅ 当前画布 0 错误 0 警告，无需修复');
  }

  pushSnapshot(currentHtml);
  const fixFn = win.eval(`(${autofixSrc})`);
  const trace = [];
  let latestRep = initialRep;

  for (let round = 1; round <= 3; round++) {
    const issues = [...latestRep.errors, ...latestRep.warnings];
    if (!issues.length) break;
    const applied = fixFn({
      issues,
      safeMarginPct: 6.0,
      viewportW: state.width,
      viewportH: state.height,
    });
    if (!applied || !applied.length) break;
    const afterRep = await runSharedIframeAudit();
    trace.push({
      round,
      actions_applied: applied,
      errors_before: latestRep.errors.length,
      errors_after: afterRep.errors.length,
    });
    latestRep = afterRep;
  }

  buildDynamicSlotsPanel();
  enableCanvasInlineEditing();
  renderAuditPanel({
    ...latestRep,
    auto_fix: {
      enabled: true,
      rounds_executed: trace.length,
      initial_errors: initialRep.errors.length,
      final_errors: latestRep.errors.length,
      trace,
    },
    note: '浏览器端 Auto-Fix 实时自愈',
  });
  showToast(`✨ 浏览器端自愈完成：${initialRep.errors.length} → ${latestRep.errors.length} 错误`);
}

export function handleDownloadHtml() {
  const html = serializeCurrentIframeHtml();
  const blob = new Blob([html], { type: 'text/html;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `assembled_${state.template}`;
  a.click();
  URL.revokeObjectURL(a.href);
  showToast('已导出当前装配完成的 HTML 源码');
}

export async function handleExport(format, switchTabFn) {
  if (!state.isLocalStudio) {
    const cmd =
      format === 'pptx'
        ? `ads pptx skills/asset-driven-designer/templates/${state.template} --brand ${state.brand} --out ./exports/deck.pptx`
        : `ads audit skills/asset-driven-designer/templates/${state.template} --brand ${state.brand} --size ${state.width}x${state.height} --export ${format}`;
    navigator.clipboard?.writeText(cmd);
    showToast(`静态模式已复制本地 CLI 导出命令（${format.toUpperCase()}），已切换至 Docs`);
    if (switchTabFn) switchTabFn('docs');
    return;
  }

  const meta = getActiveTemplateMeta();
  const isMotion = meta ? Boolean(meta.is_motion) : state.template === 'motion_showreel_master.html';
  setBusy(true, `正在通过本地引擎导出 ${format.toUpperCase()}，请稍候...`);
  try {
    const resp = await fetch('/api/export', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        html: serializeCurrentIframeHtml(),
        template: state.template,
        width: state.width,
        height: state.height,
        format,
        is_motion: isMotion,
        srt: isMotion ? $('#srtInput')?.value : null,
        bgm: isMotion ? ($('#motionBgmSelect')?.value || 'ambient') : 'none',
        mix_sfx: isMotion ? Boolean($('#motionSfxToggle')?.checked) : false,
        audio_filename: isMotion ? (state.motionAudioFilename || null) : null,
      }),
    });
    const data = await resp.json();
    if (!resp.ok || !data.download_url) {
      showToast(`导出失败：${data.error || '未知错误'}`);
      return;
    }
    const a = document.createElement('a');
    a.href = data.download_url;
    a.download = data.filename || `export.${format}`;
    a.click();
    showToast(`✅ ${format.toUpperCase()} 导出成功，已触发下载`);
    detectBackend();
  } catch (err) {
    showToast(`导出请求失败：${err.message}`);
  } finally {
    setBusy(false);
  }
}
