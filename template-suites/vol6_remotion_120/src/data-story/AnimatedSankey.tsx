/**
 * R70 | 桑基图资金与流量光流 (<AnimatedSankey>)
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { SvgDrawPath } from '../components/fx/SvgDrawPath';

export const AnimatedSankeySchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('营收来源与研发投入流向'),
});

const Inner: React.FC<z.infer<typeof AnimatedSankeySchema>> = ({ title }) => {
  const brand = useBrand();
  return (
    <AbsoluteFill style={{ padding: 72 }}>
      <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
      <svg viewBox="0 0 1100 500" style={{ width: '100%', flex: 1 }}>
        <rect x={60} y={80} width={32} height={340} rx={6} fill={brand.colors.accent} />
        <rect x={980} y={60} width={32} height={160} rx={6} fill={brand.colors.positive} />
        <rect x={980} y={260} width={32} height={160} rx={6} fill={brand.colors.accentSecondary} />
        <SvgDrawPath d="M 92 160 C 480 160, 560 140, 980 140" pathLength={1200} startFrame={8} durationFrames={45} stroke={brand.colors.positive} strokeWidth={48} />
        <SvgDrawPath d="M 92 320 C 480 320, 560 340, 980 340" pathLength={1200} startFrame={16} durationFrames={45} stroke={brand.colors.accentSecondary} strokeWidth={36} />
      </svg>
    </AbsoluteFill>
  );
};

export const AnimatedSankey: React.FC<z.infer<typeof AnimatedSankeySchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
