import { execFileSync } from "node:child_process";

export interface VideoQaReport {
  file: string;
  passed: boolean;
  durationSec: number;
  width: number;
  height: number;
  videoCodec: string;
  hasAudio: boolean;
  blackFrameDetected: boolean;
  maxVolumeDb: number | null;
  warnings: string[];
}

/** R185｜视频成片自动化质检门禁脚本（Video QA Gate） */
export function runVideoQaGate(videoPath: string): VideoQaReport {
  const probeRaw = execFileSync(
    "ffprobe",
    ["-v", "error", "-show_format", "-show_streams", "-of", "json", videoPath],
    { encoding: "utf-8" },
  );
  const probe = JSON.parse(probeRaw);
  const vStream = probe.streams?.find((s: { codec_type: string }) => s.codec_type === "video");
  const aStream = probe.streams?.find((s: { codec_type: string }) => s.codec_type === "audio");

  const warnings: string[] = [];
  const durationSec = Number(probe.format?.duration ?? 0);
  if (durationSec <= 0) warnings.push("Invalid or zero duration.");
  if (!aStream) warnings.push("No audio stream detected.");

  let blackFrameDetected = false;
  let maxVolumeDb: number | null = null;

  try {
    const blackOut = execFileSync(
      "ffmpeg",
      ["-i", videoPath, "-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"],
      { encoding: "utf-8", stdio: ["pipe", "pipe", "pipe"] },
    );
    blackFrameDetected = /black_start/.test(blackOut);
  } catch (err: unknown) {
    const stderr = String((err as { stderr?: string })?.stderr ?? "");
    blackFrameDetected = /black_start/.test(stderr);
  }

  if (aStream) {
    try {
      execFileSync("ffmpeg", ["-i", videoPath, "-af", "volumedetect", "-vn", "-f", "null", "-"], {
        encoding: "utf-8",
        stdio: ["pipe", "pipe", "pipe"],
      });
    } catch (err: unknown) {
      const stderr = String((err as { stderr?: string })?.stderr ?? "");
      const m = stderr.match(/max_volume:\s*(-?[\d.]+)\s*dB/);
      if (m) maxVolumeDb = Number(m[1]);
    }
  }

  if (blackFrameDetected) warnings.push("Black frame segment (>0.5s) detected.");
  if (maxVolumeDb !== null && maxVolumeDb > -1.0) warnings.push(`Audio peak too hot: ${maxVolumeDb} dB (> -1 dBTP).`);
  if (maxVolumeDb !== null && maxVolumeDb < -60) warnings.push(`Audio appears silent: ${maxVolumeDb} dB.`);

  return {
    file: videoPath,
    passed: warnings.length === 0,
    durationSec,
    width: Number(vStream?.width ?? 0),
    height: Number(vStream?.height ?? 0),
    videoCodec: String(vStream?.codec_name ?? "unknown"),
    hasAudio: Boolean(aStream),
    blackFrameDetected,
    maxVolumeDb,
    warnings,
  };
}
