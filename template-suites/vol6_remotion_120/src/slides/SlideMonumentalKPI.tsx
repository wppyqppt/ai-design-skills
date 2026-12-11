/**
 * R19 | 动态 PPT 04：巨型 KPI 翻牌数字冲击页 (<SlideMonumentalKPI>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';
import { OdometerNumber } from '../components/fx/OdometerNumber';

export const SlideMonumentalKPISchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('核心经营指标全面超越预期'),
  conclusion: z.string().default('自动化视频产线使单条内容交付成本下降 78%，同时保持影院级一致审美。'),
  items: z.array(z.object({
    label: z.string(),
    value: z.number(),
    decimals: z.number().default(0),
    suffix: z.string().default(''),
    delta: z.string(),
  })).default([
    { label: '年度活跃团队', value: 12850, decimals: 0, suffix: '+', delta: '+142% YoY' },
    { label: '平均渲染提速', value: 8.5, decimals: 1, suffix: '×', delta: '零掉帧' },
    { label: '客户续约率', value: 96.4, decimals: 1, suffix: '%', delta: '+6.2pt' },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideMonumentalKPISchema>> = ({ headline, conclusion, items }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const footerP = usePresetSpring(frame, 44, 'appleKeynote');

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, justifyContent: 'space-between' }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.85, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: `repeat(${layout.isVertical ? 1 : items.length}, 1fr)`, gap: 28 }}>
        {items.map((kpi, i) => {
          const cardP = usePresetSpring(frame, 8 + i * 8, 'appleKeynote');
          const badgeP = usePresetSpring(frame, 30 + i * 8, 'nikePunchy');
          return (
            <div key={i} style={{ opacity: cardP, transform: `translateY(${(1 - cardP) * 32}px)` }}>
              <LiquidGlassCard highlight={i === 0} sheenDelay={12 + i * 8}>
                <div style={{ fontSize: layout.bodySize, color: brand.colors.textSecondary, marginBottom: 14 }}>{kpi.label}</div>
                <OdometerNumber
                  value={kpi.value}
                  decimals={kpi.decimals}
                  suffix={kpi.suffix}
                  delay={12 + i * 8}
                  fontSize={layout.h1Size * 1.15}
                  color={brand.colors.textPrimary}
                />
                <div
                  style={{
                    marginTop: 18,
                    display: 'inline-block',
                    padding: '6px 14px',
                    borderRadius: 999,
                    backgroundColor: 'rgba(16,185,129,0.16)',
                    color: brand.colors.positive,
                    fontWeight: 700,
                    fontSize: layout.bodySize * 0.9,
                    transform: `scale(${badgeP})`,
                  }}
                >
                  {kpi.delta}
                </div>
              </LiquidGlassCard>
            </div>
          );
        })}
      </div>
      <div
        style={{
          padding: '18px 28px',
          borderRadius: brand.radii.sm,
          backgroundColor: brand.colors.surfaceElevated,
          borderLeft: `5px solid ${brand.colors.accent}`,
          fontSize: layout.bodySize * 1.05,
          opacity: footerP,
          transform: `translateY(${(1 - footerP) * 20}px)`,
        }}
      >
        {conclusion}
      </div>
    </AbsoluteFill>
  );
};

export const SlideMonumentalKPI: React.FC<z.infer<typeof SlideMonumentalKPISchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
