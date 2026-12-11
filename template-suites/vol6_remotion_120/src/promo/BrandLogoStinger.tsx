/**
 * R51 | 品牌 3 秒 Logo Stinger 通用片头 / 片尾 (<BrandLogoStinger>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { SvgDrawPath } from '../components/fx/SvgDrawPath';
import { usePresetSpring } from '../core/motionPresets';

export const BrandLogoStingerSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  brandName: z.string().default('AETHER'),
  slogan: z.string().default('DESIGN IN MOTION'),
});

const Inner: React.FC<z.infer<typeof BrandLogoStingerSchema>> = ({ brandName, slogan }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const sloganP = usePresetSpring(frame, 28, 'appleKeynote');

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', gap: 20 }}>
      <svg width={120} height={120} viewBox="0 0 100 100">
        <SvgDrawPath d="M50 8 L90 86 L10 86 Z" pathLength={320} startFrame={0} durationFrames={26} stroke={brand.colors.accent} strokeWidth={6} fill={brand.colors.accent} />
      </svg>
      <div style={{ fontSize: 64, fontWeight: 900, letterSpacing: '0.18em' }}>{brandName}</div>
      <div style={{ fontSize: 22, letterSpacing: '0.28em', color: brand.colors.textSecondary, opacity: sloganP }}>{slogan}</div>
    </AbsoluteFill>
  );
};

export const BrandLogoStinger: React.FC<z.infer<typeof BrandLogoStingerSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
