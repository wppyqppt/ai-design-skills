/**
 * R62 | 毛笔 / 手绘圈注 SVG 路径描边 (<BrushDrawReveal>)
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider } from '../core/brandTokens';
import { DoodleCallout } from '../components/fx/DoodleCallout';

export const BrushDrawRevealSchema = z.object({
  brandId: BrandIdSchema.default('consulting-light'),
  prefix: z.string().default('让每一个'),
  highlight: z.string().default('核心观点'),
  suffix: z.string().default('瞬间聚焦'),
});

const Inner: React.FC<z.infer<typeof BrushDrawRevealSchema>> = ({ prefix, highlight, suffix }) => (
  <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
    <div style={{ fontSize: 78, fontWeight: 800 }}>
      {prefix} <DoodleCallout variant="circle" startFrame={12}>{highlight}</DoodleCallout> {suffix}
    </div>
  </AbsoluteFill>
);

export const BrushDrawReveal: React.FC<z.infer<typeof BrushDrawRevealSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
