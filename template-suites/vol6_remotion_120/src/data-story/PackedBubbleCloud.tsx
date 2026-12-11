/**
 * R78 | 圆形紧排气泡词云聚类 (<PackedBubbleCloud>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const PackedBubbleCloudSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('年度高频关键词聚类'),
});

const Inner: React.FC<z.infer<typeof PackedBubbleCloudSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const words = [
        { text: 'Remotion', x: 540, y: 270, r: 108 },
        { text: 'AI Agent', x: 340, y: 210, r: 84 },
        { text: 'TypeScript', x: 750, y: 230, r: 78 },
        { text: 'Zod', x: 420, y: 390, r: 66 },
        { text: 'WebGL', x: 680, y: 390, r: 72 },
      ];
      return (
        <AbsoluteFill style={{ padding: 64 }}>
          <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
          <svg viewBox="0 0 1100 540" style={{ width: '100%', flex: 1 }}>
            {words.map((wItem, i) => {
              const p = usePresetSpring(frame, i * 6, 'nikePunchy');
              return (
                <g key={wItem.text} transform={`translate(${wItem.x}, ${wItem.y}) scale(${p})`}>
                  <circle r={wItem.r} fill={i === 0 ? brand.colors.accent : brand.colors.surfaceElevated} stroke={brand.colors.accent} strokeWidth={2} />
                  <text y={8} fill={brand.colors.textPrimary} fontSize={24} fontWeight={800} textAnchor="middle">{wItem.text}</text>
                </g>
              );
            })}
          </svg>
        </AbsoluteFill>
      );
    
};

export const PackedBubbleCloud: React.FC<z.infer<typeof PackedBubbleCloudSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
