/**
 * R36 | Apple 发布会级 60 秒旗舰产品大片 (<FlagshipLaunchFilm>)
 * 6-act narrative connected by VirtualCamera & optical sweeps.
 */
import React from 'react';
import { AbsoluteFill, Sequence, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { VirtualCamera } from '../core/VirtualCamera';
import { VolumetricBeamCanvas } from '../components/fx/VolumetricBeamCanvas';
import { OdometerNumber } from '../components/fx/OdometerNumber';
import { ScreenLightTransition } from '../components/fx/ScreenLightTransition';
import { usePresetSpring } from '../core/motionPresets';

export const FlagshipLaunchFilmSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  productName: z.string().default('AURORA STUDIO PRO'),
  tagline: z.string().default('速度、精密与美学的终极融合'),
  speedupFactor: z.number().default(8.5),
});

const Inner: React.FC<z.infer<typeof FlagshipLaunchFilmSchema>> = ({ productName, tagline, speedupFactor }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const titleP = usePresetSpring(frame, 10, 'appleKeynote');

  return (
    <AbsoluteFill style={{ background: brand.colors.bg }}>
      <VolumetricBeamCanvas intensity={0.65} />
      <VirtualCamera
        keyframes={[
          { frame: 0, x: 0, y: 0, zoom: 1.0, rotate: 0 },
          { frame: 180, x: 0, y: 0, zoom: 1.12, rotate: 0 },
          { frame: 360, x: -40, y: 20, zoom: 1.04, rotate: 0.6 },
          { frame: 540, x: 0, y: 0, zoom: 1.0, rotate: 0 },
        ]}
      >
        <Sequence from={0} durationInFrames={150}>
          <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}>
            <div style={{ fontSize: 22, letterSpacing: '0.28em', color: brand.colors.accent, opacity: titleP }}>INTRODUCING</div>
            <h1 style={{ fontSize: 108, fontWeight: 900, margin: '18px 0', opacity: titleP, transform: `scale(${0.92 + titleP * 0.08})` }}>{productName}</h1>
            <div style={{ fontSize: 34, color: brand.colors.textSecondary, opacity: titleP }}>{tagline}</div>
          </AbsoluteFill>
        </Sequence>
        <Sequence from={150} durationInFrames={210}>
          <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', gap: 24 }}>
            <div style={{ fontSize: 28, color: brand.colors.textSecondary }}>旗舰级渲染引擎提速</div>
            <OdometerNumber value={speedupFactor} decimals={1} suffix="×" fontSize={140} color={brand.colors.accent} />
          </AbsoluteFill>
        </Sequence>
        <Sequence from={360} durationInFrames={240}>
          <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
            <div style={{ fontSize: 72, fontWeight: 800 }}>{productName}</div>
            <div style={{ fontSize: 28, color: brand.colors.accent, marginTop: 14 }}>现已正式发布</div>
          </AbsoluteFill>
        </Sequence>
      </VirtualCamera>
      <ScreenLightTransition peakFrame={150} durationFrames={28} accentColor={brand.colors.accent} />
      <ScreenLightTransition peakFrame={360} durationFrames={28} accentColor={brand.colors.accentSecondary} />
    </AbsoluteFill>
  );
};

export const FlagshipLaunchFilm: React.FC<z.infer<typeof FlagshipLaunchFilmSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
