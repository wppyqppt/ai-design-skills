import { execFileSync } from "node:child_process";

export interface LoudnessOptions {
  inputPath: string;
  outputPath: string;
  targetI?: number;
  targetTP?: number;
  targetLRA?: number;
}

/** R209｜广播级音频响度标准化后处理（-14 LUFS） */
export function normalizeLoudness({
  inputPath,
  outputPath,
  targetI = -14,
  targetTP = -1.5,
  targetLRA = 11,
}: LoudnessOptions): void {
  const af = `loudnorm=I=${targetI}:TP=${targetTP}:LRA=${targetLRA}`;
  execFileSync(
    "ffmpeg",
    ["-y", "-i", inputPath, "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", outputPath],
    { stdio: "inherit" },
  );
}
