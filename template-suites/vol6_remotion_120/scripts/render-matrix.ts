/**
 * R120 | 多语言 / 多画幅自动化渲染编排器 (render-matrix.ts)
 * Renders all locales (zh, en, ja) x aspect ratios (16:9, 9:16, 1:1) with cover stills.
 */
import fs from 'node:fs';
import path from 'node:path';
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';

const LOCALES = ['zh', 'en', 'ja'] as const;
const ASPECTS = [
  { key: '16x9', compositionId: 'R16-SlideCover-16x9' },
  { key: '9x16', compositionId: 'R16-SlideCover-9x16' },
  { key: '1x1', compositionId: 'R16-SlideCover-1x1' },
] as const;

async function runMatrix() {
  const outRoot = path.resolve('out/matrix');
  fs.mkdirSync(outRoot, { recursive: true });
  const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });

  for (const locale of LOCALES) {
    const localeData = JSON.parse(
      fs.readFileSync(path.resolve(`data/locales/${locale}.json`), 'utf-8')
    );
    for (const aspect of ASPECTS) {
      const dir = path.join(outRoot, locale, aspect.key);
      fs.mkdirSync(dir, { recursive: true });
      const inputProps = {
        brandId: 'apple-dark',
        title: localeData.title,
        subtitle: localeData.subtitle,
      };
      const composition = await selectComposition({
        serveUrl,
        id: aspect.compositionId,
        inputProps,
      });
      const mp4Out = path.join(dir, `video_${locale}_${aspect.key}.mp4`);
      const coverOut = path.join(dir, `cover_${locale}_${aspect.key}.png`);
      await renderMedia({ composition, serveUrl, codec: 'h264', outputLocation: mp4Out, inputProps });
      await renderStill({
        composition,
        serveUrl,
        frame: Math.floor(composition.durationInFrames * 0.5),
        output: coverOut,
        inputProps,
      });
      console.log(`[MATRIX OK] ${locale}/${aspect.key}`);
    }
  }
}

runMatrix().catch((err) => {
  console.error(err);
  process.exit(1);
});
