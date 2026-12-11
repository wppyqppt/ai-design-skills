/**
 * R80 | 信息图长卷垂直镜头巡航 (<VerticalInfographicPan>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, interpolate } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const VerticalInfographicPanSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('年度行业深度信息图长卷'),
});

const Inner: React.FC<z.infer<typeof VerticalInfographicPanSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const panY = interpolate(frame, [0, 140], [0, 720], { extrapolateRight: 'clamp' });
      const blocks = ['01 宏观趋势总览', '02 细分市场渗透率', '03 技术栈演进图谱', '04 2027 展望与行动清单'];
      return (
        <AbsoluteFill style={{ overflow: 'hidden', padding: 64 }}>
          <div style={{ transform: `translateY(${-panY}px)`, display: 'flex', flexDirection: 'column', gap: 36 }}>
            <h2 style={{ margin: 0, fontSize: 52, fontWeight: 900 }}>{title}</h2>
            {blocks.map((b) => (
              <div key={b} style={{ height: 260, borderRadius: 20, background: brand.colors.surface, border: `1px solid ${brand.colors.border}`, display: 'flex', alignItems: 'center', padding: 48, fontSize: 40, fontWeight: 800 }}>
                {b}
              </div>
            ))}
          </div>
        </AbsoluteFill>
      );
    
};

export const VerticalInfographicPan: React.FC<z.infer<typeof VerticalInfographicPanSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
