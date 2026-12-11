/**
 * R29 | 动态 PPT 14：三档商业模式与定价对比页 (<SlidePricingTiers>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlidePricingTiersSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('透明灵活的商业授权方案'),
  switchFrame: z.number().default(50),
  tiers: z.array(z.object({
    name: z.string(),
    monthly: z.number(),
    yearly: z.number(),
    popular: z.boolean().default(false),
    features: z.array(z.string()),
  })).default([
    { name: '基础版', monthly: 29, yearly: 19, popular: false, features: ['全套 120 模板', '1080p 导出', '个人商用授权'] },
    { name: '专业版', monthly: 79, yearly: 59, popular: true, features: ['4K 60fps 导出', '多画幅批处理', 'Brand Token 无限制'] },
    { name: '企业版', monthly: 299, yearly: 229, popular: false, features: ['私有化云渲染', '专属品牌定制', 'SLA 技术支持'] },
  ]),
});

const Inner: React.FC<z.infer<typeof SlidePricingTiersSchema>> = ({ headline, switchFrame, tiers }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const isYearly = frame >= switchFrame;

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 28 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.8, fontWeight: 800 }}>{headline}</h2>
        <div style={{ padding: '8px 18px', borderRadius: 999, backgroundColor: brand.colors.surfaceElevated, fontWeight: 700, color: brand.colors.accent }}>
          {isYearly ? '按年订阅 (省 25%)' : '按月订阅'}
        </div>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: `repeat(${layout.isVertical ? 1 : 3}, 1fr)`, gap: 24, flex: 1 }}>
        {tiers.map((t, i) => {
          const p = usePresetSpring(frame, 6 + i * 8, 'appleKeynote');
          const price = isYearly ? t.yearly : t.monthly;
          return (
            <div key={t.name} style={{ opacity: p, transform: `translateY(${(1 - p) * 32}px)` }}>
              <LiquidGlassCard highlight={t.popular} style={{ height: '100%' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: layout.h2Size * 0.9, fontWeight: 700 }}>{t.name}</span>
                  {t.popular && <span style={{ padding: '4px 12px', borderRadius: 999, backgroundColor: brand.colors.accent, color: '#FFF', fontSize: 14, fontWeight: 700 }}>最受欢迎</span>}
                </div>
                <div style={{ fontSize: layout.h1Size, fontWeight: 800, margin: '20px 0', fontVariantNumeric: 'tabular-nums' }}>
                  ${price}<span style={{ fontSize: layout.bodySize, color: brand.colors.textSecondary }}>/月</span>
                </div>
                {t.features.map((f) => (
                  <div key={f} style={{ marginBottom: 10, fontSize: layout.bodySize, color: brand.colors.textSecondary }}>✓ {f}</div>
                ))}
              </LiquidGlassCard>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SlidePricingTiers: React.FC<z.infer<typeof SlidePricingTiersSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
