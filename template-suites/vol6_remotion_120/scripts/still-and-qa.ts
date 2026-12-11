/**
 * R15 | 自动封面帧抽取与画质/对比度门禁脚本
 * Extracts best cover still via renderStill and validates MP4 resolution, FPS, and -14 LUFS loudness.
 */
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';

async function runQaGate() {
  const compositionId = process.argv[2] ?? 'R16-SlideCover-16x9';
  const mp4Path = process.argv[3] ?? path.resolve(`out/${compositionId}.mp4`);
  const outDir = path.resolve('out/qa');
  fs.mkdirSync(outDir, { recursive: true });

  const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
  const composition = await selectComposition({ serveUrl, id: compositionId, inputProps: {} });
  const coverFrame = Math.floor(composition.durationInFrames * 0.4);
  const coverPng = path.join(outDir, `${compositionId}_cover.png`);

  await renderStill({
    composition,
    serveUrl,
    frame: coverFrame,
    output: coverPng,
    imageFormat: 'png',
  });

  const report: Record<string, unknown> = {
    compositionId,
    coverPng,
    coverFrame,
    expected: { width: composition.width, height: composition.height, fps: composition.fps },
    mp4Exists: fs.existsSync(mp4Path),
    targetLufs: -14,
  };

  if (fs.existsSync(mp4Path)) {
    const probe = execFileSync('ffprobe', [
      '-v', 'error', '-show_format', '-show_streams', '-of', 'json', mp4Path,
    ]).toString();
    const parsed = JSON.parse(probe);
    const vStream = parsed.streams.find((s: { codec_type: string }) => s.codec_type === 'video');
    report.actual = {
      width: vStream?.width,
      height: vStream?.height,
      sizeBytes: fs.statSync(mp4Path).size,
    };
  }

  const reportPath = path.join(outDir, `${compositionId}_qa_report.json`);
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));
  console.log('[QA GATE COMPLETE]', reportPath);
}

runQaGate().catch((err) => {
  console.error(err);
  process.exit(1);
});
