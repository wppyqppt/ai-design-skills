/**
 * R68 | 多维气泡图时间演进 (<AnimatedBubbleMatrix>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const AnimatedBubbleMatrixSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('行业效率 vs. 成本多维演进'),
});

const BUBBLES = [
  { name: 'AI Video', x0: 200, y0: 420, x1: 880, y1: 140, r: 58, hi: true },
  { name: 'SaaS', x0: 320, y0: 360, x1: 680, y1: 220, r: 44, hi: false },
  { name: 'Agency', x0: 460, y0: 290, x1: 520, y1: 310, r: 36, hi: false },
];

const Inner: React.FC<z.infer<typeof AnimatedBubbleMatrixSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const t = interpolate(frame, [0, 100], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ padding: 72 }}>
      <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
      <svg viewBox="0 0 1100 540" style={{ width: '100%', flex: 1 }}>
        <line x1={80} y1={480} x2={1040} y2={480} stroke={brand.colors.border} strokeWidth={2} />
        <line x1={80} y1={60} x2={80} y2={480} stroke={brand.colors.border} strokeWidth={2} />
        {BUBBLES.map((b) => {
          const cx = b.x0 + (b.x1 - b.x0) * t;
          const cy = b.y0 + (b.y1 - b.y0) * t;
          return (
            <g key={b.name}>
              <line x1={b.x0} y1={b.y0} x2={cx} y2={cy} stroke={brand.colors.border} strokeDasharray="6 6" />
              <circle cx={cx} cy={cy} r={b.r} fill={b.hi ? brand.colors.accent : brand.colors.textSecondary} opacity={b.hi ? 0.85 : 0.4} />
              <text x={cx} y={cy + 6} fill="#FFFFFF" fontSize={20} fontWeight={700} textAnchor="middle">{b.name}</text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

export const AnimatedBubbleMatrix: React.FC<z.infer<typeof AnimatedBubbleMatrixSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
