/**
 * R73 | 科学双轴实验对比与误差带 (<ScienceDualAxis>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { SvgDrawPath } from '../components/fx/SvgDrawPath';

export const ScienceDualAxisSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('对照组 vs 实验组响应曲线'),
});

const Inner: React.FC<z.infer<typeof ScienceDualAxisSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      return (
        <AbsoluteFill style={{ padding: 72, gap: 20 }}>
          <h2 style={{ margin: 0, fontSize: 42, fontWeight: 800 }}>{title}</h2>
          <svg viewBox="0 0 1100 480" style={{ width: '100%', flex: 1 }}>
            <SvgDrawPath d="M 80 380 Q 420 340 1020 260" pathLength={1200} startFrame={6} durationFrames={42} stroke={brand.colors.textSecondary} strokeWidth={5} />
            <SvgDrawPath d="M 80 380 Q 460 220 1020 90" pathLength={1200} startFrame={12} durationFrames={42} stroke={brand.colors.accent} strokeWidth={6} />
          </svg>
        </AbsoluteFill>
      );
    
};

export const ScienceDualAxis: React.FC<z.infer<typeof ScienceDualAxisSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
