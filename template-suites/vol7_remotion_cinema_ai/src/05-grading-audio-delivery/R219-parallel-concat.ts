import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawn } from "node:child_process";

export interface ChapterRange {
  name: string;
  startFrame: number;
  endFrame: number;
}

/** R219｜长视频分段并行渲染与无损拼接脚本 */
export async function renderChaptersAndConcat(
  entryPoint: string,
  compositionId: string,
  chapters: ChapterRange[],
  workDir: string,
  finalOutputPath: string,
): Promise<void> {
  fs.mkdirSync(workDir, { recursive: true });
  const segmentPaths: string[] = [];

  await Promise.all(
    chapters.map(
      (ch, idx) =>
        new Promise<void>((resolve, reject) => {
          const out = path.join(workDir, `seg_${String(idx).padStart(2, "0")}_${ch.name}.mp4`);
          segmentPaths[idx] = out;
          const proc = spawn(
            "npx",
            ["remotion", "render", entryPoint, compositionId, out, `--frames=${ch.startFrame}-${ch.endFrame}`],
            { stdio: "inherit" },
          );
          proc.on("close", (code) => (code === 0 ? resolve() : reject(new Error(`Segment ${ch.name} failed (${code})`))));
        }),
    ),
  );

  const listFile = path.join(workDir, "concat_list.txt");
  fs.writeFileSync(listFile, segmentPaths.map((p) => `file '${path.resolve(p)}'`).join("\n"), "utf-8");
  execFileSync("ffmpeg", ["-y", "-f", "concat", "-safe", "0", "-i", listFile, "-c", "copy", finalOutputPath], {
    stdio: "inherit",
  });
}
