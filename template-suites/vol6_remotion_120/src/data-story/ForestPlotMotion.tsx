/**
 * R75 | A/B 实验置信区间森林图 (<ForestPlotMotion>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const ForestPlotMotionSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('A/B 实验核心指标 95% CI'),
});

const Inner: React.FC<z.infer<typeof ForestPlotMotionSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const metrics = [
        { label: '次日留存', mean: 0.42, lo: 0.18, hi: 0.66 },
        { label: '付费率', mean: 0.28, lo: 0.06, hi: 0.50 },
        { label: '跳出率', mean: -0.35, lo: -0.58, hi: -0.12 },
      ];
      const p = usePresetSpring(frame, 8, 'swissCrisp', 28);
      return (
        <AbsoluteFill style={{ padding: 72, gap: 24 }}>
          <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
          <svg viewBox="0 0 1100 440" style={{ width: '100%', flex: 1 }}>
            <line x1={550} y1={40} x2={550} y2={400} stroke={brand.colors.border} strokeDasharray="6 6" strokeWidth={2} />
            {metrics.map((m, i) => {
              const y = 110 + i * 110;
              const col = m.mean >= 0 ? brand.colors.positive : brand.colors.negative;
              return (
                <g key={m.label}>
                  <text x={80} y={y + 8} fill={brand.colors.textPrimary} fontSize={26} fontWeight={700}>{m.label}</text>
                  <line x1={550 + m.lo * 400 * p} y1={y} x2={550 + m.hi * 400 * p} y2={y} stroke={col} strokeWidth={6} strokeLinecap="round" />
                  <circle cx={550 + m.mean * 400 * p} cy={y} r={12} fill={col} />
                </g>
              );
            })}
          </svg>
        </AbsoluteFill>
      );
    
};

export const ForestPlotMotion: React.FC<z.infer<typeof ForestPlotMotionSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
