/**
 * R67 | 折线面积图生长与关键拐点气泡 (<AnimatedLineArea>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { SvgDrawPath } from '../components/fx/SvgDrawPath';

export const AnimatedLineAreaSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('月度渲染吞吐量增长曲线'),
  values: z.array(z.number()).default([18, 26, 35, 52, 68, 94, 128]),
});

const Inner: React.FC<z.infer<typeof AnimatedLineAreaSchema>> = ({ title, values }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const maxV = Math.max(...values, 1);
  const pts = values.map((v, i) => ({
    x: 80 + (i / (values.length - 1)) * 1040,
    y: 460 - (v / maxV) * 360,
    v,
  }));
  const d = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');
  const bubbleOp = interpolate(frame, [40, 56], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ padding: 72, gap: 24 }}>
      <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
      <svg viewBox="0 0 1200 520" style={{ width: '100%', flex: 1 }}>
        <SvgDrawPath d={d} pathLength={1600} startFrame={6} durationFrames={50} stroke={brand.colors.accent} strokeWidth={6} />
        <g opacity={bubbleOp}>
          <circle cx={pts[pts.length - 1].x} cy={pts[pts.length - 1].y} r={10} fill={brand.colors.accent} />
          <text x={pts[pts.length - 1].x - 16} y={pts[pts.length - 1].y - 24} fill={brand.colors.textPrimary} fontSize={28} fontWeight={800} textAnchor="end">
            Peak: {values[values.length - 1]}K
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

export const AnimatedLineArea: React.FC<z.infer<typeof AnimatedLineAreaSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
