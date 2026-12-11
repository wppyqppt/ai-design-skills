/**
 * R77 | 年度热力日历逐月点亮 (<HeatmapCalendarMotion>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const HeatmapCalendarMotionSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('年度 365 天贡献热力图'),
});

const Inner: React.FC<z.infer<typeof HeatmapCalendarMotionSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const cols = 26;
      const rows = 7;
      const activeCol = Math.floor(frame / 3);
      return (
        <AbsoluteFill style={{ padding: 72, justifyContent: 'center', gap: 28 }}>
          <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
          <div style={{ display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: 8 }}>
            {Array.from({ length: cols * rows }, (_, idx) => {
              const c = idx % cols;
              const lit = c <= activeCol;
              const lvl = ((idx * 17) % 4) + 1;
              return <div key={idx} style={{ aspectRatio: '1', borderRadius: 6, background: lit ? brand.colors.positive : brand.colors.surface, opacity: lit ? 0.25 * lvl : 0.4 }} />;
            })}
          </div>
        </AbsoluteFill>
      );
    
};

export const HeatmapCalendarMotion: React.FC<z.infer<typeof HeatmapCalendarMotionSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
