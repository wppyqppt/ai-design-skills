/**
 * R32 | 动态 PPT 17：客户案例成果背书页 (<SlideCaseStudy>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';
import { OdometerNumber } from '../components/fx/OdometerNumber';

export const SlideCaseStudySchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  quote: z.string().default('“接入这套 Remotion 模板库后，我们季度产品发布片的制作周期从两周压缩到了半天。”'),
  author: z.string().default('品牌市场副总裁 · 某科技独角兽'),
  metrics: z.array(z.object({ label: z.string(), value: z.number(), suffix: z.string() })).default([
    { label: '人效提升', value: 3.2, suffix: '×' },
    { label: '交付周期缩短', value: 85, suffix: '%' },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideCaseStudySchema>> = ({ quote, author, metrics }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const qP = usePresetSpring(frame, 6, 'editorialSlow');

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, justifyContent: 'center' }}>
      <div style={{ display: 'grid', gridTemplateColumns: layout.isVertical ? '1fr' : '1.4fr 1fr', gap: 40, alignItems: 'center' }}>
        <div style={{ opacity: qP, transform: `translateY(${(1 - qP) * 24}px)` }}>
          <div style={{ fontSize: 80, lineHeight: 0.6, color: brand.colors.accent, fontFamily: brand.typography.serif }}>“</div>
          <p style={{ fontSize: layout.h2Size * 1.15, lineHeight: 1.45, fontWeight: 600, margin: '20px 0' }}>{quote}</p>
          <div style={{ fontSize: layout.bodySize, color: brand.colors.textSecondary }}>— {author}</div>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 22 }}>
          {metrics.map((m, i) => (
            <LiquidGlassCard key={m.label} highlight={i === 0}>
              <div style={{ fontSize: layout.bodySize, color: brand.colors.textSecondary, marginBottom: 8 }}>{m.label}</div>
              <OdometerNumber value={m.value} decimals={m.value % 1 === 0 ? 0 : 1} suffix={m.suffix} delay={16 + i * 10} fontSize={layout.h1Size} color={brand.colors.accent} />
            </LiquidGlassCard>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const SlideCaseStudy: React.FC<z.infer<typeof SlideCaseStudySchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
