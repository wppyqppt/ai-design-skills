/**
 * R39 | 开发者 CLI 终端 + 代码 Magic Move 演变宣传片 (<DevCLIMagicMove>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { CodeSpotlightWindow } from '../components/fx/CodeSpotlightWindow';
import { usePresetSpring } from '../core/motionPresets';

export const DevCLIMagicMoveSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  installCmd: z.string().default('npx remotion-vol6 init --brand apple-dark'),
});

const Inner: React.FC<z.infer<typeof DevCLIMagicMoveSchema>> = ({ installCmd }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const showRefactored = frame >= 75;
  const p = usePresetSpring(frame, showRefactored ? 75 : 0, 'appleKeynote');

  const beforeLines = [
    'const timeline = createLegacyTimeline();',
    'timeline.addTrack("video", { fps: 30 });',
    'timeline.setKeyframe(0, { opacity: 0, y: 40 });',
    'timeline.setKeyframe(24, { opacity: 1, y: 0 });',
    'await exportManualRender(timeline);',
  ];
  const afterLines = [
    'import { SlideCover } from "@vol6/slides";',
    'export const Video = () => <SlideCover brandId="apple-dark" />;',
    `// $ ${installCmd.slice(0, Math.max(0, Math.floor((frame - 80) * 1.1)))}`,
  ];

  return (
    <AbsoluteFill style={{ padding: 90, justifyContent: 'center', gap: 28 }}>
      <div style={{ fontFamily: brand.typography.mono, fontSize: 22, color: brand.colors.accent }}>
        {showRefactored ? 'AFTER · 3 LINES WITH VOL6 SDK' : 'BEFORE · LEGACY IMPERATIVE CODE'}
      </div>
      <div style={{ transform: `scale(${0.96 + p * 0.04})` }}>
        <CodeSpotlightWindow
          title={showRefactored ? 'Video.tsx — Refactored' : 'legacy.ts'}
          lines={showRefactored ? afterLines : beforeLines}
          focusLines={showRefactored ? [2] : [3, 4]}
          fontSize={24}
        />
      </div>
    </AbsoluteFill>
  );
};

export const DevCLIMagicMove: React.FC<z.infer<typeof DevCLIMagicMoveSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
