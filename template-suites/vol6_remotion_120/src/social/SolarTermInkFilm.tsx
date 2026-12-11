/**
 * R90 | 二十四节气新中式水墨动画短片 (<SolarTermInkFilm>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { PrintTextureOverlay } from '../core/PrintTextureOverlay';
import { DeterministicParticles } from '../core/DeterministicParticles';

export const SolarTermInkFilmSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('大雪 · 岁暮清寒'),
});

const Inner: React.FC<z.infer<typeof SolarTermInkFilmSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const p = usePresetSpring(frame, 12, 'editorialSlow');
      return (
        <AbsoluteFill style={{ background: '#F3EEE4', color: '#1F1D1A', alignItems: 'center', justifyContent: 'center' }}>
          <DeterministicParticles preset="snow" count={42} seed="solar-snow" />
          <div style={{ writingMode: 'vertical-rl', fontFamily: brand.typography.serif, fontSize: 84, letterSpacing: '0.3em', fontWeight: 700, opacity: p }}>{title}</div>
          <PrintTextureOverlay kind="washi-fiber" opacity={0.2} />
        </AbsoluteFill>
      );
    
};

export const SolarTermInkFilm: React.FC<z.infer<typeof SolarTermInkFilmSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
