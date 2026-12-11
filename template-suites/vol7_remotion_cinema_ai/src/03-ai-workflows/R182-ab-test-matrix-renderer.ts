export interface AbMatrixConfig {
  hooks: string[];
  palettes: string[];
  ctas: string[];
  compositionId: string;
}

/** R182｜投放素材 A/B 测试多版本批量渲染器 */
export function generateAbTestMatrix(config: AbMatrixConfig) {
  const jobs: Array<{
    variantId: string;
    outputFile: string;
    compositionId: string;
    props: { hook: string; palette: string; cta: string };
  }> = [];

  config.hooks.forEach((hook, hi) => {
    config.palettes.forEach((palette, pi) => {
      config.ctas.forEach((cta, ci) => {
        const variantId = `H${hi + 1}_P${pi + 1}_C${ci + 1}`;
        jobs.push({
          variantId,
          outputFile: `out/ab_${config.compositionId}_${variantId}.mp4`,
          compositionId: config.compositionId,
          props: { hook, palette, cta },
        });
      });
    });
  });
  return jobs;
}
