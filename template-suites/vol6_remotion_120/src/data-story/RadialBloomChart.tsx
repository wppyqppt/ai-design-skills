/**
 * R71 | 环形 / 玫瑰图扇区错峰绽放 (<RadialBloomChart>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const RadialBloomChartSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('渠道占比分布'),
});

const Inner: React.FC<z.infer<typeof RadialBloomChartSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const sectors = [
        { label: '直客', pct: 42, color: brand.colors.accent },
        { label: '生态合作', pct: 31, color: brand.colors.accentSecondary },
        { label: '自助订阅', pct: 27, color: brand.colors.positive },
      ];
      let acc = 0;
      const p = usePresetSpring(frame, 6, 'appleKeynote');
      return (
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', gap: 24 }}>
          <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
          <svg width={440} height={440} viewBox="0 0 240 240">
            {sectors.map((s) => {
              const dash = (s.pct / 100) * 502 * p;
              const offset = -(acc / 100) * 502;
              acc += s.pct;
              return <circle key={s.label} cx={120} cy={120} r={80} fill="none" stroke={s.color} strokeWidth={34} strokeDasharray={`${dash} 502`} strokeDashoffset={offset} transform="rotate(-90 120 120)" />;
            })}
            <text x={120} y={128} fill={brand.colors.textPrimary} fontSize={32} fontWeight={900} textAnchor="middle">{Math.round(100 * p)}%</text>
          </svg>
        </AbsoluteFill>
      );
    
};

export const RadialBloomChart: React.FC<z.infer<typeof RadialBloomChartSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
