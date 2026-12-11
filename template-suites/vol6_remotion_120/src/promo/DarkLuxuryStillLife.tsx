/**
 * R46 | 暗场奢品腕表 / 香氛微光缓推宣传片 (<DarkLuxuryStillLife>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { VolumetricBeamCanvas } from '../components/fx/VolumetricBeamCanvas';

export const DarkLuxuryStillLifeSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  maison: z.string().default('MAISON CHRONO'),
  edition: z.string().default('NOIR EDITION · GENÈVE'),
});

const Inner: React.FC<z.infer<typeof DarkLuxuryStillLifeSchema>> = ({ maison, edition }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const push = interpolate(frame, [0, 150], [1.0, 1.04]);
  const fade = interpolate(frame, [10, 45], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ background: '#050507', alignItems: 'center', justifyContent: 'center' }}>
      <VolumetricBeamCanvas color="rgba(251, 191, 36, 0.18)" intensity={0.7} />
      <div style={{ textAlign: 'center', transform: `scale(${push})`, opacity: fade, zIndex: 2 }}>
        <div style={{ fontFamily: brand.typography.serif, fontSize: 82, letterSpacing: '0.26em', color: '#F5E6C8' }}>{maison}</div>
        <div style={{ marginTop: 20, fontFamily: brand.typography.mono, fontSize: 22, letterSpacing: '0.32em', color: '#A39478' }}>{edition}</div>
      </div>
    </AbsoluteFill>
  );
};

export const DarkLuxuryStillLife: React.FC<z.infer<typeof DarkLuxuryStillLifeSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
