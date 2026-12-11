/**
 * R42 | Before / After 对比滑块性能/画质提速片 (<BeforeAfterSlider>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const BeforeAfterSliderSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  beforeLabel: z.string().default('BEFORE · 传统渲染 120s'),
  afterLabel: z.string().default('AFTER · GPU 引擎 14s'),
  badgeText: z.string().default('4K 渲染提速 8.5×'),
});

const Inner: React.FC<z.infer<typeof BeforeAfterSliderSchema>> = ({ beforeLabel, afterLabel, badgeText }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const pct = 50 + Math.sin(frame * 0.065) * 34;

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: '#18181B', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ fontSize: 54, fontWeight: 800, color: '#71717A' }}>{beforeLabel}</div>
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background: `linear-gradient(135deg, ${brand.colors.accent}, #1E1B4B)`,
          clipPath: `inset(0 ${100 - pct}% 0 0)`,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <div style={{ fontSize: 54, fontWeight: 800, color: '#FFFFFF' }}>{afterLabel}</div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', top: 0, bottom: 0, left: `${pct}%`, width: 4, backgroundColor: '#FFFFFF', boxShadow: '0 0 24px #FFFFFF' }}>
        <div style={{ position: 'absolute', top: '50%', left: -26, width: 56, height: 56, borderRadius: 999, background: 'rgba(255,255,255,0.92)', color: '#111', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 900 }}>
          ⇄
        </div>
      </div>
      <div style={{ position: 'absolute', bottom: 48, left: '50%', transform: 'translateX(-50%)', padding: '12px 28px', borderRadius: 999, background: 'rgba(0,0,0,0.72)', color: '#FFF', fontSize: 24, fontWeight: 700 }}>
        {badgeText}
      </div>
    </AbsoluteFill>
  );
};

export const BeforeAfterSlider: React.FC<z.infer<typeof BeforeAfterSliderSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
