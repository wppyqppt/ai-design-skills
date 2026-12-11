import os from "node:os";

export interface DistributedRenderPlan {
  mode: "local-multicore" | "aws-lambda";
  concurrency: number;
  framesPerLambda?: number;
  region?: string;
  cliCommand: string;
}

/** R184｜Remotion Lambda / 多核并发分布式渲染调度模板 */
export function buildDistributedRenderPlan(
  entryPoint: string,
  compositionId: string,
  outputPath: string,
  mode: "local-multicore" | "aws-lambda" = "local-multicore",
): DistributedRenderPlan {
  if (mode === "aws-lambda") {
    const region = process.env.REMOTION_AWS_REGION ?? "us-east-1";
    const fn = process.env.REMOTION_LAMBDA_FN ?? "remotion-render-4-0";
    const site = process.env.REMOTION_SITE_URL ?? "https://your-site.s3.amazonaws.com/index.html";
    return {
      mode,
      concurrency: 100,
      framesPerLambda: 20,
      region,
      cliCommand: `npx remotion lambda render ${site} ${compositionId} --region=${region} --function-name=${fn} --frames-per-lambda=20`,
    };
  }
  const cores = Math.max(2, Math.floor(os.cpus().length * 0.75));
  return {
    mode,
    concurrency: cores,
    cliCommand: `npx remotion render ${entryPoint} ${compositionId} ${outputPath} --concurrency=${cores}`,
  };
}
