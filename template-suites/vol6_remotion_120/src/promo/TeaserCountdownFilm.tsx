/**
 * R52 | 神秘感新品倒计时悬念预告片 (<TeaserCountdownFilm>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { VolumetricBeamCanvas } from '../components/fx/VolumetricBeamCanvas';

export const TeaserCountdownFilmSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  launchDate: z.string().default('2026.12.24'),
  teaserText: z.string().default('SOMETHING BIG IS COMING'),
});

const Inner: React.FC<z.infer<typeof TeaserCountdownFilmSchema>> = ({ launchDate, teaserText }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const blackout = frame > 130;

  return (
    <AbsoluteFill style={{ background: '#030406', alignItems: 'center', justifyContent: 'center' }}>
      {!blackout && <VolumetricBeamCanvas intensity={0.8} />}
      <div style={{ textAlign: 'center', zIndex: 2 }}>
        {!blackout && <div style={{ fontSize: 28, letterSpacing: '0.32em', color: brand.colors.textSecondary, marginBottom: 20 }}>{teaserText}</div>}
        <div style={{ fontFamily: brand.typography.mono, fontSize: 96, fontWeight: 900, letterSpacing: '0.14em', color: '#FFFFFF' }}>{launchDate}</div>
      </div>
    </AbsoluteFill>
  );
};

export const TeaserCountdownFilm: React.FC<z.infer<typeof TeaserCountdownFilmSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
