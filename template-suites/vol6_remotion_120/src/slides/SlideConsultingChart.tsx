/**
 * R22 | 动态 PPT 07：麦肯锡结论式数据图表页 (<SlideConsultingChart>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlideConsultingChartSchema = z.object({
  brandId: BrandIdSchema.default('consulting-light'),
  actionTitle: z.string().default('2026 年 Q4 自动化产线贡献 68% 新增产能，成为核心增长引擎'),
  bars: z.array(z.object({ label: z.string(), value: z.number(), highlight: z.boolean().default(false) })).default([
    { label: 'Q1', value: 32, highlight: false },
    { label: 'Q2', value: 48, highlight: false },
    { label: 'Q3', value: 71, highlight: false },
    { label: 'Q4', value: 118, highlight: true },
  ]),
  insights: z.array(z.string()).default([
    '模板复用率从 34% 跃升至 94%，边际交付成本趋近于零',
    '单客户多画幅交付周期由 5 天缩短至 15 分钟',
    '高毛利订阅收入占比提升 22 个百分点',
  ]),
});

const Inner: React.FC<z.infer<typeof SlideConsultingChartSchema>> = ({ actionTitle, bars, insights }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const maxVal = Math.max(...bars.map((b) => b.value), 1);

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 32 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.72, fontWeight: 800, lineHeight: 1.25 }}>{actionTitle}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: layout.isVertical ? '1fr' : '1.25fr 1fr', gap: 36, flex: 1, alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'flex-end', gap: 28, height: 380, padding: '24px 20px', borderBottom: `2px solid ${brand.colors.border}` }}>
          {bars.map((b, i) => {
            const p = usePresetSpring(frame, 8 + i * 8, 'swissCrisp', 26);
            const h = (b.value / maxVal) * 290 * p;
            return (
              <div key={b.label} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10 }}>
                <div style={{ fontWeight: 700, fontSize: layout.bodySize, color: b.highlight ? brand.colors.accent : brand.colors.textSecondary }}>
                  {Math.round(b.value * p)}
                </div>
                <div
                  style={{
                    width: '72%',
                    height: h,
                    borderRadius: '8px 8px 0 0',
                    backgroundColor: b.highlight ? brand.colors.accent : brand.colors.surfaceElevated,
                    border: `1px solid ${brand.colors.border}`,
                  }}
                />
                <div style={{ fontWeight: 600, fontSize: layout.bodySize }}>{b.label}</div>
              </div>
            );
          })}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {insights.map((text, i) => {
            const p = usePresetSpring(frame, 20 + i * 10, 'appleKeynote');
            return (
              <div key={i} style={{ opacity: p, transform: `translateX(${(1 - p) * 32}px)` }}>
                <LiquidGlassCard style={{ padding: 20 }}>
                  <div style={{ fontSize: layout.bodySize * 0.85, color: brand.colors.accent, fontWeight: 700, marginBottom: 6 }}>SO WHAT 0{i + 1}</div>
                  <div style={{ fontSize: layout.bodySize, lineHeight: 1.45 }}>{text}</div>
                </LiquidGlassCard>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const SlideConsultingChart: React.FC<z.infer<typeof SlideConsultingChartSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
