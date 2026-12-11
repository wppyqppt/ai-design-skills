/**
 * R47 | Bento 特性矩阵全特性波浪弹入宣传片 (<BentoFeatureMatrix>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const BentoFeatureMatrixSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  cards: z.array(z.object({ title: z.string(), metric: z.string(), span: z.number().default(1) })).default([
    { title: '全帧率物理引擎', metric: '60 FPS', span: 2 },
    { title: '多画幅适配', metric: '4×', span: 1 },
    { title: '品牌换肤', metric: '1-Click', span: 1 },
    { title: '可复用特效组件', metric: '120+', span: 2 },
  ]),
});

const Inner: React.FC<z.infer<typeof BentoFeatureMatrixSchema>> = ({ cards }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const focusIdx = Math.floor(frame / 45) % cards.length;

  return (
    <AbsoluteFill style={{ padding: 72, justifyContent: 'center' }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 24 }}>
        {cards.map((c, i) => {
          const p = usePresetSpring(frame, i * 7, 'appleKeynote');
          return (
            <div key={c.title} style={{ gridColumn: `span ${c.span}`, opacity: p, transform: `scale(${0.92 + p * 0.08})` }}>
              <LiquidGlassCard highlight={i === focusIdx} style={{ minHeight: 220, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                <div style={{ fontSize: 24, color: brand.colors.textSecondary }}>{c.title}</div>
                <div style={{ fontSize: 64, fontWeight: 900, color: i === focusIdx ? brand.colors.accent : brand.colors.textPrimary }}>{c.metric}</div>
              </LiquidGlassCard>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const BentoFeatureMatrix: React.FC<z.infer<typeof BentoFeatureMatrixSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
