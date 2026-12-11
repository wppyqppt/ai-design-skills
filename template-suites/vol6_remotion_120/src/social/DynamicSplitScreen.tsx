/**
 * R87 | 动态 Bento 多画面分屏混剪 (<DynamicSplitScreen>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const DynamicSplitScreenSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('MULTI-ANGLE REEL'),
});

const Inner: React.FC<z.infer<typeof DynamicSplitScreenSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const w1 = 50 + Math.sin(frame * 0.06) * 20;
      return (
        <AbsoluteFill style={{ padding: 36, display: 'grid', gridTemplateColumns: `${w1}% ${100 - w1}%`, gap: 18 }}>
          <LiquidGlassCard highlight style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 40, fontWeight: 800 }}>CAM A · {title}</LiquidGlassCard>
          <div style={{ display: 'grid', gridTemplateRows: '1fr 1fr', gap: 18 }}>
            <LiquidGlassCard style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 32, fontWeight: 700 }}>CAM B</LiquidGlassCard>
            <LiquidGlassCard style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 32, fontWeight: 700 }}>CAM C</LiquidGlassCard>
          </div>
        </AbsoluteFill>
      );
    
};

export const DynamicSplitScreen: React.FC<z.infer<typeof DynamicSplitScreenSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
