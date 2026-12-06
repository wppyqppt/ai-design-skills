/* ============================================================================
   Motion Playback Controller & Client/Server SRT Beat Sync
   ============================================================================ */

import { $, $$, showToast, state } from './state.js';

let _renderAuditCallback = null;
let _voiceAudioEl = null;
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
  if (_voiceAudioEl && !state.motionPlaying && Number.isFinite(_voiceAudioEl.duration)) {
    try {
      _voiceAudioEl.currentTime = Math.min(_voiceAudioEl.duration, state.motionTime);
    } catch (_) {}
  }
}

export function stopMotionPlayback() {
  state.motionPlaying = false;
  if (state.motionRafId) cancelAnimationFrame(state.motionRafId);
  state.motionRafId = null;
  state.motionLastTs = null;
  if (_voiceAudioEl) {
    try { _voiceAudioEl.pause(); } catch (_) {}
  }
  if ($('#playPauseBtn')) $('#playPauseBtn').textContent = '▶ 播放';
}

export function toggleMotionPlayback() {
  if (state.motionPlaying) {
    stopMotionPlayback();
    return;
  }
  state.motionPlaying = true;
  if ($('#playPauseBtn')) $('#playPauseBtn').textContent = '⏸ 暂停';
  if (_voiceAudioEl) {
    try {
      _voiceAudioEl.currentTime = state.motionTime >= state.motionDuration - 0.15 ? 0 : state.motionTime;
      _voiceAudioEl.play().catch(() => {});
    } catch (_) {}
  }
  state.motionLastTs = performance.now();
  const step = (now) => {
    if (!state.motionPlaying) return;
    const dt = (now - state.motionLastTs) / 1000;
    state.motionLastTs = now;
    let nextT = state.motionTime + dt;
    if (nextT >= state.motionDuration) {
      nextT = 0;
      if (_voiceAudioEl) {
        try {
          _voiceAudioEl.currentTime = 0;
          _voiceAudioEl.play().catch(() => {});
        } catch (_) {}
      }
    }
    seekMotion(nextT);
    state.motionRafId = requestAnimationFrame(step);
  };
  state.motionRafId = requestAnimationFrame(step);
}

export async function handleSynthesizeVoice() {
  const script = ($('#voiceScriptInput')?.value || '').trim();
  if (!script) return showToast('请先输入口播文案（每行一句）');
  if (!state.isLocalStudio) {
    const cmd = `ads voice --text "${script.replace(/\n+/g, ' ')}" --out-dir ./voice_pkg`;
    navigator.clipboard?.writeText(cmd);
    showToast('静态模式已复制 `ads voice` 本地配音命令');
    return;
  }
  const btn = $('#synthVoiceBtn');
  if (btn) btn.disabled = true;
  showToast('🎙️ 正在合成语音并计算精确 SRT 节拍...');
  try {
    const resp = await fetch('/api/voice', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: script, shots: 3 }),
    });
    const data = await resp.json();
    if (!resp.ok || data.error) throw new Error(data.error || `HTTP ${resp.status}`);
    if ($('#srtInput')) $('#srtInput').value = data.srt_text || '';
    state.motionAudioFilename = data.audio_filename;
    state.motionAudioUrl = data.audio_url;
    _voiceAudioEl = new Audio(data.audio_url);
    _voiceAudioEl.preload = 'auto';
    await applySrtSync();
    showToast(`🎙️ 配音合成成功（${data.provider} · ${Number(data.duration_sec || 0).toFixed(1)}s），点「▶ 播放」可带声预览`);
  } catch (err) {
    showToast(`配音合成失败：${err.message}`);
  } finally {
    if (btn) btn.disabled = false;
  }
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
