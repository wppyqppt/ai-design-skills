/**
 * motion_core.js — Deterministic Motion Engine for Remotion Vol.2 (M01-M60)
 * Strict constraints: NO Math.random(), NO Date.now().
 * All randomness uses seededRandom(seed). All rendering is driven by window.renderAt(t).
 */
(function (global) {
  'use strict';

  function seededRandom(seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function clamp(v, min, max) {
    return v < min ? min : v > max ? max : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  const Easings = {
    linear: (t) => t,
    easeOutExpo: (t) => (t >= 1 ? 1 : t <= 0 ? 0 : 1 - Math.pow(2, -10 * t)),
    easeInExpo: (t) => (t <= 0 ? 0 : Math.pow(2, 10 * t - 10)),
    easeInOutExpo: (t) =>
      t <= 0 ? 0 : t >= 1 ? 1 : t < 0.5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2,
    easeOutCubic: (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3),
    easeInCubic: (t) => Math.pow(clamp(t, 0, 1), 3),
    easeInOutCubic: (t) => {
      const x = clamp(t, 0, 1);
      return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
    },
    easeOutQuart: (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 4),
    easeInOutQuart: (t) => {
      const x = clamp(t, 0, 1);
      return x < 0.5 ? 8 * x * x * x * x : 1 - Math.pow(-2 * x + 2, 4) / 2;
    },
    easeOutQuint: (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 5),
    easeOutBack: (t) => {
      const c1 = 1.70158;
      const c3 = c1 + 1;
      const x = clamp(t, 0, 1);
      return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    },
    steps: (n) => (t) => Math.floor(clamp(t, 0, 0.999999) * n) / n,
  };

  function interpolate(value, inputRange, outputRange, options) {
    const opts = options || {};
    const extL = opts.extrapolateLeft || 'clamp';
    const extR = opts.extrapolateRight || 'clamp';
    const easing = opts.easing || Easings.linear;

    if (inputRange.length < 2 || inputRange.length !== outputRange.length) {
      return outputRange[0] || 0;
    }

    let i = 0;
    while (i < inputRange.length - 2 && value > inputRange[i + 1]) {
      i++;
    }

    const inMin = inputRange[i];
    const inMax = inputRange[i + 1];
    const outMin = outputRange[i];
    const outMax = outputRange[i + 1];

    if (inMax === inMin) return outMax;
    let progress = (value - inMin) / (inMax - inMin);

    if (progress < 0) {
      if (extL === 'clamp') progress = 0;
    } else if (progress > 1) {
      if (extR === 'clamp') progress = 1;
    }

    const eased = progress >= 0 && progress <= 1 ? easing(progress) : progress;
    return outMin + eased * (outMax - outMin);
  }

  /**
   * Analytical Remotion-compatible physical spring solver.
   * spring({ frame, fps, config: { damping, stiffness, mass } }) -> value near [0..1]
   */
  function spring(params) {
    const frame = params.frame || 0;
    const fps = params.fps || 60;
    const cfg = params.config || {};
    const damping = cfg.damping !== undefined ? cfg.damping : 14;
    const stiffness = cfg.stiffness !== undefined ? cfg.stiffness : 180;
    const mass = cfg.mass !== undefined ? cfg.mass : 1;
    const overshootClamping = !!cfg.overshootClamping;

    if (frame <= 0) return 0;
    const t = frame / fps;
    const omega0 = Math.sqrt(stiffness / mass);
    const zeta = damping / (2 * Math.sqrt(stiffness * mass));

    let val;
    if (zeta < 1) {
      const omegaD = omega0 * Math.sqrt(1 - zeta * zeta);
      val =
        1 -
        Math.exp(-zeta * omega0 * t) *
          (Math.cos(omegaD * t) + ((zeta * omega0) / omegaD) * Math.sin(omegaD * t));
    } else if (Math.abs(zeta - 1) < 1e-6) {
      val = 1 - Math.exp(-omega0 * t) * (1 + omega0 * t);
    } else {
      const s1 = -omega0 * (zeta - Math.sqrt(zeta * zeta - 1));
      const s2 = -omega0 * (zeta + Math.sqrt(zeta * zeta - 1));
      val = 1 - (s2 * Math.exp(s1 * t) - s1 * Math.exp(s2 * t)) / (s2 - s1);
    }

    if (overshootClamping) val = clamp(val, 0, 1);
    return val;
  }

  function springAt(t, delay, config, fps) {
    const localT = t - (delay || 0);
    if (localT <= 0) return 0;
    const f = fps || 60;
    return spring({ frame: localT * f, fps: f, config: config || { damping: 14, stiffness: 180, mass: 1 } });
  }

  function hexToRgba(hex, alpha) {
    const h = hex.replace('#', '');
    const r = parseInt(h.substring(0, 2), 16);
    const g = parseInt(h.substring(2, 4), 16);
    const b = parseInt(h.substring(4, 6), 16);
    return `rgba(${r},${g},${b},${alpha})`;
  }

  function mountPlayer() {
    const spec = global.TIMELINE_SPEC;
    const renderAt = global.renderAt;
    if (!spec || typeof renderAt !== 'function') return;

    const params = new URLSearchParams(global.location ? global.location.search : '');
    const isHeadless = params.get('headless') === '1';
    const initialT = params.has('t') ? parseFloat(params.get('t')) || 0 : 0;

    const stage = document.getElementById('stage');
    if (stage && spec.width && spec.height) {
      stage.style.setProperty('--stage-w', spec.width + 'px');
      stage.style.setProperty('--stage-h', spec.height + 'px');
      stage.style.aspectRatio = `${spec.width} / ${spec.height}`;
    }

    let currentT = clamp(initialT, 0, spec.duration);
    let playing = !isHeadless && !params.has('t');
    let loop = true;
    let lastRafTs = null;

    function safeRender(t) {
      currentT = clamp(t, 0, spec.duration);
      renderAt(currentT);
      if (hudTime) {
        const frame = Math.round(currentT * (spec.fps || 60));
        hudTime.textContent = `${currentT.toFixed(2)}s / ${spec.duration.toFixed(2)}s · F${String(frame).padStart(3, '0')}`;
      }
      if (hudScrub) {
        hudScrub.value = String(currentT);
      }
    }

    let hudTime = null;
    let hudScrub = null;
    let hudPlayBtn = null;
    let hudEl = null;

    if (!isHeadless) {
      hudEl = document.createElement('div');
      hudEl.className = 'motion-hud';

      const beatTicks = (spec.beats || [])
        .map((b) => `<span class="beat-tick" style="left:${clamp((b / spec.duration) * 100, 0, 100)}%"></span>`)
        .join('');

      const aspectBtns =
        spec.supportsAspectSwitch && stage
          ? `<button class="hud-btn" data-action="aspect" title="切换 16:9 / 9:16">16:9 / 9:16</button>`
          : '';

      hudEl.innerHTML = `
        <div class="hud-left">
          <span class="hud-badge">${spec.id}</span>
          <span class="hud-title">${spec.title}</span>
        </div>
        <div class="hud-center">
          <button class="hud-btn" data-action="play">暂停</button>
          <button class="hud-btn" data-action="restart">重播</button>
          <div class="hud-scrub-wrap">
            <div class="hud-beats">${beatTicks}</div>
            <input class="hud-scrub" type="range" min="0" max="${spec.duration}" step="${(1 / (spec.fps || 60)).toFixed(4)}" value="${currentT}" />
          </div>
          <span class="hud-time">0.00s</span>
        </div>
        <div class="hud-right">
          ${aspectBtns}
          <span class="hud-fps">${spec.fps || 60}fps</span>
        </div>
      `;
      document.body.appendChild(hudEl);

      hudPlayBtn = hudEl.querySelector('[data-action="play"]');
      hudScrub = hudEl.querySelector('.hud-scrub');
      hudTime = hudEl.querySelector('.hud-time');

      hudPlayBtn.addEventListener('click', () => {
        playing = !playing;
        lastRafTs = null;
        hudPlayBtn.textContent = playing ? '暂停' : '播放';
      });

      hudEl.querySelector('[data-action="restart"]').addEventListener('click', () => {
        currentT = 0;
        playing = true;
        lastRafTs = null;
        hudPlayBtn.textContent = '暂停';
        safeRender(0);
      });

      const aspectBtn = hudEl.querySelector('[data-action="aspect"]');
      if (aspectBtn && stage) {
        let isVertical = spec.height > spec.width;
        aspectBtn.addEventListener('click', () => {
          isVertical = !isVertical;
          stage.classList.toggle('vertical', isVertical);
          stage.style.aspectRatio = isVertical ? '9 / 16' : '16 / 9';
          safeRender(currentT);
        });
      }

      hudScrub.addEventListener('input', (e) => {
        playing = false;
        lastRafTs = null;
        hudPlayBtn.textContent = '播放';
        safeRender(parseFloat(e.target.value));
      });

      window.addEventListener('keydown', (e) => {
        if (e.code === 'Space') {
          e.preventDefault();
          hudPlayBtn.click();
        } else if (e.code === 'KeyR') {
          hudEl.querySelector('[data-action="restart"]').click();
        } else if (e.code === 'ArrowRight') {
          playing = false;
          hudPlayBtn.textContent = '播放';
          safeRender(currentT + 1 / (spec.fps || 60));
        } else if (e.code === 'ArrowLeft') {
          playing = false;
          hudPlayBtn.textContent = '播放';
          safeRender(currentT - 1 / (spec.fps || 60));
        } else if (e.code === 'KeyH') {
          hudEl.classList.toggle('hidden');
        }
      });
    }

    safeRender(currentT);

    function tick(rafTs) {
      if (playing) {
        if (lastRafTs !== null) {
          const dt = Math.min((rafTs - lastRafTs) / 1000, 0.1);
          currentT += dt;
          if (currentT > spec.duration) {
            currentT = loop ? currentT % spec.duration : spec.duration;
          }
          safeRender(currentT);
        }
        lastRafTs = rafTs;
      }
      global.requestAnimationFrame(tick);
    }

    if (!isHeadless) {
      global.requestAnimationFrame(tick);
    }
  }

  global.MotionCore = {
    seededRandom,
    clamp,
    lerp,
    Easings,
    interpolate,
    spring,
    springAt,
    hexToRgba,
    mountPlayer,
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mountPlayer);
  } else {
    setTimeout(mountPlayer, 0);
  }
})(window);
