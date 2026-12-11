import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { runPreflightCheck } from "./R216-preflight-check";
import { exportSubtitles } from "./R218-subtitle-exporter";
import { runVideoQaGate } from "../03-ai-workflows/R185-video-qa-gate";
import type { SubtitleCue } from "../shared/types";

export interface DeliverPackOptions {
  entryPoint: string;
  masterCompositionId: string;
  shortsCompositionId: string;
  propsJsonPath: string;
  outputDir: string;
  coverFrame?: number;
}

/** R220｜商业项目一键交付打包器（deliver-pack） */
export function buildDeliveryPackage({
  entryPoint,
  masterCompositionId,
  shortsCompositionId,
  propsJsonPath,
  outputDir,
  coverFrame = 30,
}: DeliverPackOptions): void {
  const preflight = runPreflightCheck(propsJsonPath);
  if (!preflight.ok) {
    throw new Error(`Preflight failed: missing=${preflight.missingAssets.join(", ")}`);
  }

  fs.mkdirSync(outputDir, { recursive: true });
  const masterPath = path.join(outputDir, "01_Master_16x9.mp4");
  const shortsPath = path.join(outputDir, "02_Shorts_9x16.mp4");
  const coverPath = path.join(outputDir, "03_Cover_Thumbnail.png");
  const srtPath = path.join(outputDir, "04_Subtitles.srt");
  const qaPath = path.join(outputDir, "05_QA_Report.json");

  execFileSync("npx", ["remotion", "render", entryPoint, masterCompositionId, masterPath, `--props=${propsJsonPath}`], { stdio: "inherit" });
  execFileSync("npx", ["remotion", "render", entryPoint, shortsCompositionId, shortsPath, `--props=${propsJsonPath}`], { stdio: "inherit" });
  execFileSync("npx", ["remotion", "still", entryPoint, masterCompositionId, coverPath, `--frame=${coverFrame}`, `--props=${propsJsonPath}`], { stdio: "inherit" });

  const propsData = JSON.parse(fs.readFileSync(propsJsonPath, "utf-8"));
  const cues: SubtitleCue[] = propsData.subtitles ?? [];
  exportSubtitles(cues, srtPath);

  const qaReport = runVideoQaGate(masterPath);
  fs.writeFileSync(qaPath, JSON.stringify({ preflight, masterQa: qaReport }, null, 2), "utf-8");
}
