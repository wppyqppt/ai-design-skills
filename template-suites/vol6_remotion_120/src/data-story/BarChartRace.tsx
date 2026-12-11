/**
 * R66 | 条形图排名竞速 (<BarChartRace>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const BarChartRaceSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('全球 AI 视频工具热度竞速 (2022–2026)'),
  items: z.array(z.object({ name: z.string(), start: z.number(), end: z.number(), color: z.string() })).default([
    { name: 'Remotion Studio', start: 28, end: 98, color: '#3B82F6' },
    { name: 'Engine Alpha', start: 54, end: 82, color: '#10B981' },
    { name: 'MotionLab', start: 42, end: 74, color: '#F59E0B' },
    { name: 'VideoKit', start: 65, end: 69, color: '#A855F7' },
    { name: 'ClipFlow', start: 35, end: 58, color: '#EC4899' },
  ]),
});

const Inner: React.FC<z.infer<typeof BarChartRaceSchema>> = ({ title, items }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const t = interpolate(frame, [0, 140], [0, 1], { extrapolateRight: 'clamp' });
  const year = Math.round(2022 + t * 4);
  const scored = items
    .map((it) => ({ ...it, val: it.start + (it.end - it.start) * t }))
    .sort((a, b) => b.val - a.val);
  const maxV = Math.max(...scored.map((s) => s.val), 1);

  return (
    <AbsoluteFill style={{ padding: 72, gap: 28 }}>
      <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 22 }}>
        {scored.map((row) => (
          <div key={row.name} style={{ display: 'flex', alignItems: 'center', gap: 20 }}>
            <div style={{ width: 220, fontSize: 24, fontWeight: 700, textAlign: 'right' }}>{row.name}</div>
            <div style={{ flex: 1, background: brand.colors.surface, borderRadius: 10, height: 52, overflow: 'hidden' }}>
              <div style={{ width: `${(row.val / maxV) * 100}%`, height: '100%', background: row.color, borderRadius: 10 }} />
            </div>
            <div style={{ width: 90, fontSize: 26, fontWeight: 800, fontVariantNumeric: 'tabular-nums' }}>{row.val.toFixed(1)}</div>
          </div>
        ))}
      </div>
      <div style={{ position: 'absolute', right: 80, bottom: 56, fontSize: 120, fontWeight: 900, opacity: 0.14, fontVariantNumeric: 'tabular-nums' }}>{year}</div>
    </AbsoluteFill>
  );
};

export const BarChartRace: React.FC<z.infer<typeof BarChartRaceSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
