/**
 * R45 | 新消费 / 美妆 / 咖啡 15 秒质感氛围短片 (<ConsumerLifestyleFilm>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { PrintTextureOverlay } from '../core/PrintTextureOverlay';
import { usePresetSpring } from '../core/motionPresets';

export const ConsumerLifestyleFilmSchema = z.object({
  brandId: BrandIdSchema.default('eastern-ink'),
  brandTitle: z.string().default('BOTANICA ROASTERY'),
  notes: z.string().default('耶加雪菲 · 柑橘花香 · 浅中烘焙'),
});

const Inner: React.FC<z.infer<typeof ConsumerLifestyleFilmSchema>> = ({ brandTitle, notes }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const kenBurns = interpolate(frame, [0, 150], [1, 1.07]);
  const p = usePresetSpring(frame, 14, 'editorialSlow');

  return (
    <AbsoluteFill style={{ background: '#F5EFE6', color: '#2B2620', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(circle at 60% 40%, #E7DAC7 0%, #F5EFE6 70%)', transform: `scale(${kenBurns})` }} />
      <div style={{ position: 'relative', zIndex: 2, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 24}px)` }}>
        <div style={{ fontFamily: brand.typography.serif, fontSize: 72, letterSpacing: '0.16em', fontWeight: 700 }}>{brandTitle}</div>
        <div style={{ marginTop: 20, fontSize: 28, letterSpacing: '0.12em', color: '#6E6254' }}>{notes}</div>
      </div>
      <PrintTextureOverlay kind="washi-fiber" opacity={0.18} />
    </AbsoluteFill>
  );
};

export const ConsumerLifestyleFilm: React.FC<z.infer<typeof ConsumerLifestyleFilmSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
