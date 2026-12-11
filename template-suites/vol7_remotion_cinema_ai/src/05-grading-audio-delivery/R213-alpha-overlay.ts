import { execFileSync } from "node:child_process";

export interface AlphaOverlayOptions {
  entryPoint: string;
  compositionId: string;
  outputPath: string;
  format?: "webm-vp9" | "mov-prores4444";
  propsPath?: string;
}

/** R213｜透明通道贴片素材渲染模式（Alpha Overlay Export） */
export function renderAlphaOverlay({
  entryPoint,
  compositionId,
  outputPath,
  format = "webm-vp9",
  propsPath,
}: AlphaOverlayOptions): void {
  const codecFlags =
    format === "mov-prores4444"
      ? ["--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png"]
      : ["--codec=vp9", "--pixel-format=yuva420p", "--image-format=png"];
  const args = ["remotion", "render", entryPoint, compositionId, outputPath, ...codecFlags];
  if (propsPath) args.push(`--props=${propsPath}`);
  execFileSync("npx", args, { stdio: "inherit" });
}
