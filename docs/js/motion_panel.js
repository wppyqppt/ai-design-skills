/* ============================================================================
   Motion Playback Controller & Client/Server SRT Beat Sync
   ============================================================================ */

import { $, $$, showToast, state } from './state.js';

let _renderAuditCallback = null;
export function registerMotionAuditRenderer(fn) {
  _renderAuditCallback = fn;
}

export function seekMotion(t) {
  state.motionTime = Math.max(0, Math.min(state.motionDuration, Number(t) || 0));
  if ($('#timeSlider')) $('#timeSlider').value = String(state.motionTime);
  if ($('#timeReadout')) $('#timeReadout').textContent = `${state.motionTime.toFixed(2)}s`;
  const win = $('#previewFrame')?.contentWindow;
  if (win && typeof win.renderAt === 'function') {
    win.renderAt(state.motionTime);
  }
}

export function stopMotionPlayback() {
  state.motionPlaying = false;
  if (state.motionRafId) cancelAnimationFrame(state.motionRafId);
  state.motionRafId = null;
  state.motionLastTs = null;
  if ($('#playPauseBtn')) $('#playPauseBtn').textContent = '▶ 播放';
}

export function toggleMotionPlayback() {
  if (state.motionPlaying) {
    stopMotionPlayback();
    return;
  }
  state.motionPlaying = true;
  if ($('#playPauseBtn')) $('#playPauseBtn').textContent = '⏸ 暂停';
  state.motionLastTs = performance.now();
  const step = (now) => {
    if (!state.motionPlaying) return;
    const dt = (now - state.motionLastTs) / 1000;
    state.motionLastTs = now;
    let nextT = state.motionTime + dt;
    if (nextT >= state.motionDuration) nextT = 0;
    seekMotion(nextT);
    state.motionRafId = requestAnimationFrame(step);
  };
  state.motionRafId = requestAnimationFrame(step);
}

function parseSrtClientSide(rawText) {
  const blocks = rawText.replace(/\r\n/g, '\n').trim().split(/\n{2,}/);
  const toSec = (s) => {
    const m = s.match(/(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})/);
    if (!m) return 0;
    return Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3]) + Number(m[4].padEnd(3, '0')) / 1000;
  };
  const cues = [];
  for (const b of blocks) {
    const lines = b.split('\n').map((l) => l.trim()).filter(Boolean);
    const arrowIdx = lines.findIndex((l) => l.includes('-->'));
    if (arrowIdx === -1) continue;
    const [a, c] = lines[arrowIdx].split('-->');
    const start = Number(toSec(a).toFixed(3));
    const end = Number(Math.max(toSec(c), start + 0.25).toFixed(3));
    const text = lines.slice(arrowIdx + 1).join(' ').trim();
    if (text) cues.push({ index: cues.length + 1, start, visual_start: Math.max(0, Number((start - 0.06).toFixed(3))), end, text });
  }
  if (!cues.length) return null;
  const dur = Number((cues[cues.length - 1].end + 0.8).toFixed(2));
  const c2 = cues[Math.min(1, cues.length - 1)];
  const c3 = cues[cues.length - 1];
  const s1End = cues.length >= 2 ? Math.max(1.2, c2.visual_start) : dur * 0.33;
  const s2End = cues.length >= 3 ? Math.max(s1End + 1.2, c3.visual_start) : dur * 0.68;
  const shots = [
    { id: 1, name: 'OPENING', start: 0, end: s1End, peak_t: Number((s1End * 0.55).toFixed(2)) },
    { id: 2, name: 'TELEMETRY', start: s1End, end: s2End, peak_t: Number((s1End + (s2End - s1End) * 0.55).toFixed(2)) },
    { id: 3, name: 'OUTRO_CTA', start: s2End, end: dur, peak_t: Number((s2End + (dur - s2End) * 0.55).toFixed(2)) },
  ];
  const sfx_cues = [
    { t: 0.05, type: 'soft_riser_in', reason: 'Opening kinetic title entrance' },
    { t: Number(s1End.toFixed(2)), type: 'air_whoosh_clean', reason: 'Spatial transition into TELEMETRY' },
    { t: Number(s2End.toFixed(2)), type: 'warm_sub_resolve', reason: 'Outro CTA lockup' },
  ];
  return { duration: dur, fps: 30, shots, subtitles: cues, sfx_cues };
}

export async function applySrtSync() {
  const srtText = $('#srtInput')?.value.trim();
  if (!srtText) return showToast('请先粘贴 SRT 字幕内容');
  let spec = null;
  if (state.isLocalStudio) {
    try {
      const resp = await fetch('/api/sync-srt', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ srt: srtText, fps: 30, lead_ms: 60 }),
      });
      if (resp.ok) spec = await resp.json();
    } catch (_) {}
  }
  if (!spec) spec = parseSrtClientSide(srtText);
  if (!spec) return showToast('未能解析到有效的 SRT 时间戳');

  state.activeTimelineSpec = spec;
  state.motionDuration = spec.duration;
  $('#timeSlider').max = String(spec.duration);
  $('#motionDurLabel').textContent = `${spec.duration.toFixed(1)}s`;

  const win = $('#previewFrame')?.contentWindow;
  if (win && typeof win.applyTimelineSpec === 'function') {
    win.applyTimelineSpec(spec);
    seekMotion(spec.shots[0].peak_t || 1.0);
  }
  const jumpBtns = $$('#shotJumpBtns .seg-btn');
  spec.shots.slice(0, 3).forEach((sh, i) => {
    if (jumpBtns[i]) {
      jumpBtns[i].dataset.t = String(sh.peak_t);
      jumpBtns[i].textContent = `S${sh.id} (${sh.start.toFixed(1)}s)`;
    }
  });
  if (_renderAuditCallback) {
    _renderAuditCallback({
      status: 'PASS',
      summary: { error_count: 0, warning_count: (spec.rhythm_warnings || []).length },
      errors: [],
      warnings: (spec.rhythm_warnings || []).map((w) => ({ code: w.code, message: w.message })),
      sfx_cues: spec.sfx_cues || [],
      note: `已对齐 ${spec.subtitles.length} 条字幕，总时长 ${spec.duration}s`,
    });
  }
  showToast(`已对齐 ${spec.subtitles.length} 句口播并生成 ${spec.sfx_cues.length} 个克制音效点`);
}
