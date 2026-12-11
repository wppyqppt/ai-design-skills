export type ExportPresetName =
  | "web-hq"
  | "4k-master"
  | "social-fast"
  | "alpha-overlay"
  | "gif-crisp";

export interface ExportPresetConfig {
  name: ExportPresetName;
  description: string;
  codec: string;
  pixelFormat: string;
  crf?: number;
  fps?: number;
  scale?: number;
  extension: string;
  extraCliFlags: string[];
}

/** R212｜多平台黄金编码导出预设集（export-presets） */
export const EXPORT_PRESETS: Record<ExportPresetName, ExportPresetConfig> = {
  "web-hq": {
    name: "web-hq",
    description: "H.264 CRF 18 yuv420p for crisp web playback",
    codec: "h264",
    pixelFormat: "yuv420p",
    crf: 18,
    extension: "mp4",
    extraCliFlags: ["--codec=h264", "--pixel-format=yuv420p", "--crf=18"],
  },
  "4k-master": {
    name: "4k-master",
    description: "H.265 60fps 4K archival master",
    codec: "h265",
    pixelFormat: "yuv420p10le",
    crf: 16,
    fps: 60,
    scale: 2,
    extension: "mp4",
    extraCliFlags: ["--codec=h265", "--pixel-format=yuv420p10le", "--crf=16", "--scale=2"],
  },
  "social-fast": {
    name: "social-fast",
    description: "1080p bitrate-controlled export to resist platform re-compression",
    codec: "h264",
    pixelFormat: "yuv420p",
    crf: 20,
    extension: "mp4",
    extraCliFlags: ["--codec=h264", "--pixel-format=yuv420p", "--crf=20", "--x264-preset=medium"],
  },
  "alpha-overlay": {
    name: "alpha-overlay",
    description: "VP9 / ProRes 4444 with true Alpha channel",
    codec: "vp9",
    pixelFormat: "yuva420p",
    extension: "webm",
    extraCliFlags: ["--codec=vp9", "--image-format=png", "--pixel-format=yuva420p"],
  },
  "gif-crisp": {
    name: "gif-crisp",
    description: "256-color two-pass palette-optimized crisp GIF",
    codec: "gif",
    pixelFormat: "rgba",
    extension: "gif",
    extraCliFlags: ["--codec=gif", "--every-nth-frame=2"],
  },
};

export function buildRemotionRenderArgs(
  entryPoint: string,
  compositionId: string,
  outputPath: string,
  preset: ExportPresetName,
): string[] {
  const cfg = EXPORT_PRESETS[preset];
  return ["remotion", "render", entryPoint, compositionId, outputPath, ...cfg.extraCliFlags];
}
