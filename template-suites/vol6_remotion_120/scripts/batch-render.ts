/**
 * R09 | 数据驱动千人千面批量渲染 CLI 管线
 * Reads data/sample-batch.json (or CSV), renders personalized MP4s with resume & retry.
 */
import fs from 'node:fs';
import path from 'node:path';
import { bundle } from '@remotion/bundler';
import { renderMedia, selectComposition } from '@remotion/renderer';

interface BatchRow {
  id: string;
  compositionId: string;
  brandId?: string;
  props: Record<string, unknown>;
}

async function runBatch() {
  const inputPath = process.argv[2] ?? path.resolve('data/sample-batch.json');
  const outDir = path.resolve('out/batch');
  fs.mkdirSync(outDir, { recursive: true });

  const rows: BatchRow[] = JSON.parse(fs.readFileSync(inputPath, 'utf-8'));
  const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });

  for (let i = 0; i < rows.length; i++) {
    const row = rows[i];
    const outputLocation = path.join(outDir, `${row.id}.mp4`);
    if (fs.existsSync(outputLocation)) {
      console.log(`[SKIP] ${row.id} already rendered`);
      continue;
    }

    let attempt = 0;
    while (attempt < 3) {
      try {
        attempt++;
        const inputProps = { brandId: row.brandId ?? 'apple-dark', ...row.props };
        const composition = await selectComposition({ serveUrl, id: row.compositionId, inputProps });
        console.log(`[${i + 1}/${rows.length}] Rendering ${row.id} (${row.compositionId})...`);
        await renderMedia({
          composition,
          serveUrl,
          codec: 'h264',
          outputLocation,
          inputProps,
          onProgress: ({ progress }) => {
            process.stdout.write(`\r  -> ${Math.round(progress * 100)}%`);
          },
        });
        console.log(`\n[OK] ${outputLocation}`);
        break;
      } catch (err) {
        console.error(`\n[RETRY ${attempt}/3] ${row.id} failed:`, err);
        if (attempt >= 3) throw err;
      }
    }
  }
}

runBatch().catch((err) => {
  console.error(err);
  process.exit(1);
});
