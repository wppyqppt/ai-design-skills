/**
 * R63 | 新中式竖排题签与朱红印章落印 (<EasternSealTitle>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { PrintTextureOverlay } from '../core/PrintTextureOverlay';
import { usePresetSpring } from '../core/motionPresets';

export const EasternSealTitleSchema = z.object({
  brandId: BrandIdSchema.default('eastern-ink'),
  verticalTitle: z.string().default('山河入画 · 岁时清欢'),
  sealText: z.string().default('雅集'),
});

const Inner: React.FC<z.infer<typeof EasternSealTitleSchema>> = ({ verticalTitle, sealText }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const textP = usePresetSpring(frame, 8, 'editorialSlow');
  const sealP = usePresetSpring(frame, 36, 'nikePunchy');

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'row', gap: 36 }}>
      <div
        style={{
          writingMode: 'vertical-rl',
          fontFamily: brand.typography.serif,
          fontSize: 72,
          letterSpacing: '0.28em',
          fontWeight: 700,
          opacity: textP,
        }}
      >
        {verticalTitle}
      </div>
      <div
        style={{
          width: 68,
          height: 68,
          borderRadius: 8,
          backgroundColor: '#B92B27',
          color: '#FAF6EE',
          fontFamily: brand.typography.serif,
          fontSize: 28,
          fontWeight: 800,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          opacity: sealP,
          transform: `scale(${1.35 - 0.35 * sealP})`,
        }}
      >
        {sealText}
      </div>
      <PrintTextureOverlay kind="washi-fiber" opacity={0.2} />
    </AbsoluteFill>
  );
};

export const EasternSealTitle: React.FC<z.infer<typeof EasternSealTitleSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
