import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

export interface RegressionResult {
  frame: number;
  currentPath: string;
  baselinePath: string;
  matched: boolean;
  status: "pass" | "diff" | "baseline_created";
}

/** R215｜帧级视觉回归快照测试（Deterministic Frame Test） */
export function runFrameRegression(
  entryPoint: string,
  compositionId: string,
  keyFrames: number[],
  snapshotDir: string,
): RegressionResult[] {
  fs.mkdirSync(snapshotDir, { recursive: true });
  const results: RegressionResult[] = [];

  for (const f of keyFrames) {
    const baselinePath = path.join(snapshotDir, `${compositionId}_f${f}_baseline.png`);
    const currentPath = path.join(snapshotDir, `${compositionId}_f${f}_current.png`);
    execFileSync("npx", ["remotion", "still", entryPoint, compositionId, currentPath, `--frame=${f}`], {
      stdio: "pipe",
    });

    if (!fs.existsSync(baselinePath)) {
      fs.copyFileSync(currentPath, baselinePath);
      results.push({ frame: f, currentPath, baselinePath, matched: true, status: "baseline_created" });
      continue;
    }

    const hashA = crypto.createHash("sha256").update(fs.readFileSync(baselinePath)).digest("hex");
    const hashB = crypto.createHash("sha256").update(fs.readFileSync(currentPath)).digest("hex");
    const matched = hashA === hashB;
    results.push({ frame: f, currentPath, baselinePath, matched, status: matched ? "pass" : "diff" });
  }
  return results;
}
