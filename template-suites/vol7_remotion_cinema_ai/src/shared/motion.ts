import { Easing, interpolate } from "remotion";

/** Deterministic 1D value noise for organic motion without Math.random() */
export function deterministicNoise(t: number, seed = 1): number {
  const x = Math.sin(t * 1.17 + seed * 13.37) * 0.52
    + Math.sin(t * 2.71 + seed * 7.13) * 0.31
    + Math.sin(t * 5.03 + seed * 3.79) * 0.17;
  return x;
}

/** Clamp helper */
export function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v));
}

/** Smooth cubic ease-out progress between [startFrame, startFrame + duration] */
export function progressInRange(
  frame: number,
  startFrame: number,
  durationInFrames: number,
): number {
  return interpolate(
    frame,
    [startFrame, startFrame + Math.max(1, durationInFrames)],
    [0, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    },
  );
}

/** Format animated counter value cleanly */
export function formatMetricValue(
  value: number,
  decimals = 0,
  prefix = "",
  suffix = "",
): string {
  const fixed = decimals > 0 ? value.toFixed(decimals) : Math.round(value).toLocaleString("en-US");
  return `${prefix}${fixed}${suffix}`;
}

/** Beat pulse [0..1] synchronized to BPM */
export function beatPulse(frame: number, bpm: number, fps = 30): number {
  const framesPerBeat = (60 / bpm) * fps;
  const phase = (frame % framesPerBeat) / framesPerBeat;
  return Math.pow(1 - phase, 3);
}

/** Deterministic scramble decode text effect */
const GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*+";
export function decodeText(target: string, progress: number, seed = 7): string {
  const p = clamp01(progress);
  const revealed = Math.floor(target.length * p);
  let out = "";
  for (let i = 0; i < target.length; i++) {
    const ch = target[i];
    if (ch === " " || i < revealed) {
      out += ch;
    } else {
      const idx = Math.abs(Math.floor(Math.sin((i + 1) * 19.1 + p * 97 + seed) * 1000)) % GLYPHS.length;
      out += GLYPHS[idx];
    }
  }
  return out;
}
