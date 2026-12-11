/**
 * R30 | 动态 PPT 15：财务桥接瀑布图汇报页 (<SlideFinancialBridge>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';

export const SlideFinancialBridgeSchema = z.object({
  brandId: BrandIdSchema.default('consulting-light'),
  headline: z.string().default('FY26 净利润桥接拆解 (单位: 百万美元)'),
  steps: z.array(z.object({ label: z.string(), delta: z.number(), isTotal: z.boolean().default(false) })).default([
    { label: '期初营收', delta: 100, isTotal: true },
    { label: '新客增长', delta: 48, isTotal: false },
    { label: '老客增购', delta: 24, isTotal: false },
    { label: '算力成本', delta: -18, isTotal: false },
    { label: '研发投入', delta: -22, isTotal: false },
    { label: '期末净利', delta: 132, isTotal: true },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideFinancialBridgeSchema>> = ({ headline, steps }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  let running = 0;
  const computed = steps.map((s) => {
    const start = s.isTotal ? 0 : running;
    const end = s.isTotal ? s.delta : running + s.delta;
    running = end;
    return { ...s, low: Math.min(start, end), high: Math.max(start, end) };
  });
  const maxVal = Math.max(...computed.map((c) => c.high), 1);

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 32 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.78, fontWeight: 800 }}>{headline}</h2>
      <div style={{ flex: 1, display: 'flex', alignItems: 'flex-end', gap: 22, paddingBottom: 32 }}>
        {computed.map((c, i) => {
          const p = usePresetSpring(frame, 6 + i * 8, 'swissCrisp', 24);
          const bottomPct = (c.low / maxVal) * 78;
          const heightPct = ((c.high - c.low) / maxVal) * 78 * p;
          const fill = c.isTotal ? brand.colors.accent : c.delta >= 0 ? brand.colors.positive : brand.colors.negative;
          return (
            <div key={c.label} style={{ flex: 1, height: '100%', position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', alignItems: 'center' }}>
              <div style={{ position: 'absolute', bottom: `${bottomPct}%`, width: '68%', height: `${heightPct}%`, backgroundColor: fill, borderRadius: 6 }} />
              <div style={{ position: 'absolute', bottom: `${bottomPct + heightPct + 2}%`, fontWeight: 700, fontSize: layout.bodySize, color: fill }}>
                {c.isTotal ? c.delta : c.delta > 0 ? `+${c.delta}` : c.delta}
              </div>
              <div style={{ marginTop: 12, fontSize: layout.bodySize * 0.9, fontWeight: 600 }}>{c.label}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SlideFinancialBridge: React.FC<z.infer<typeof SlideFinancialBridgeSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
