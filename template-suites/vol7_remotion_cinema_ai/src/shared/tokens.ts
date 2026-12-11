export const FONT_STACKS = {
  sans: '"Inter", "Noto Sans SC", "PingFang SC", -apple-system, BlinkMacSystemFont, sans-serif',
  serif: '"Instrument Serif", "Noto Serif SC", "Songti SC", Georgia, serif',
  mono: '"JetBrains Mono", "SF Mono", "Fira Code", ui-monospace, monospace',
} as const;

export const PALETTES = {
  techDark: {
    bg: "#05070D",
    surface: "#0D1322",
    border: "rgba(148, 163, 184, 0.18)",
    text: "#F8FAFC",
    muted: "#94A3B8",
    accent: "#22D3EE",
    accentAlt: "#6366F1",
  },
  saasLight: {
    bg: "#F8FAFC",
    surface: "#FFFFFF",
    border: "rgba(15, 23, 42, 0.10)",
    text: "#0F172A",
    muted: "#475569",
    accent: "#2563EB",
    accentAlt: "#10B981",
  },
  ramsWarm: {
    bg: "#EAE7E1",
    surface: "#F5F3EE",
    border: "rgba(28, 25, 23, 0.14)",
    text: "#1C1917",
    muted: "#57534E",
    accent: "#EA580C",
    accentAlt: "#0F766E",
  },
  luxuryDark: {
    bg: "#070708",
    surface: "#121215",
    border: "rgba(212, 175, 55, 0.25)",
    text: "#F5F2EB",
    muted: "#A8A29E",
    accent: "#D4AF37",
    accentAlt: "#CBD5E1",
  },
  biotechIce: {
    bg: "#F2F8FA",
    surface: "#FFFFFF",
    border: "rgba(14, 116, 144, 0.16)",
    text: "#0B2239",
    muted: "#4B6584",
    accent: "#0891B2",
    accentAlt: "#0D9488",
  },
  financeForest: {
    bg: "#081C18",
    surface: "#0E2A24",
    border: "rgba(212, 175, 55, 0.22)",
    text: "#F4F6F0",
    muted: "#9DB5AC",
    accent: "#C8A96A",
    accentAlt: "#34D399",
  },
  cafeWarm: {
    bg: "#F6EFE6",
    surface: "#FFFBF5",
    border: "rgba(92, 61, 46, 0.15)",
    text: "#2C1D16",
    muted: "#7A5C4D",
    accent: "#B45309",
    accentAlt: "#3F6212",
  },
  sportKinetic: {
    bg: "#09090B",
    surface: "#18181B",
    border: "rgba(255, 255, 255, 0.14)",
    text: "#FAFAFA",
    muted: "#A1A1AA",
    accent: "#CCFF00",
    accentAlt: "#FF3B30",
  },
} as const;

export const SPRING_PRESETS = {
  snappy: { damping: 18, stiffness: 220, mass: 0.7 },
  cinematic: { damping: 24, stiffness: 90, mass: 1.1 },
  bouncy: { damping: 11, stiffness: 180, mass: 0.8 },
  heavy: { damping: 26, stiffness: 140, mass: 1.6 },
} as const;

export const SAFE_ZONES = {
  "16:9": { top: 64, bottom: 72, left: 88, right: 88 },
  "9:16": { top: 150, bottom: 260, left: 64, right: 120 },
  "1:1": { top: 72, bottom: 72, left: 72, right: 72 },
  "3:4": { top: 96, bottom: 112, left: 64, right: 64 },
} as const;

export function bpmToFramesPerBeat(bpm: number, fps = 30): number {
  return (60 / bpm) * fps;
}
