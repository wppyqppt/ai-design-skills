/**
 * R23 | 动态 PPT 08：竞品四象限与雷达定位页 (<SlideMarketPositioning>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';

export const SlideMarketPositioningSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('竞争格局：唯一兼具工程自动化与影院级审美的方案'),
  xAxisLabel: z.string().default('工程自动化程度 →'),
  yAxisLabel: z.string().default('视觉与动效品质 →'),
  competitors: z.array(z.object({ name: z.string(), x: z.number(), y: z.number(), isSelf: z.boolean().default(false) })).default([
    { name: '传统剪辑软件', x: 0.22, y: 0.78, isSelf: false },
    { name: '在线模板工具', x: 0.55, y: 0.35, isSelf: false },
    { name: '脚本拼贴工具', x: 0.72, y: 0.28, isSelf: false },
    { name: '我们的方案', x: 0.86, y: 0.88, isSelf: true },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideMarketPositioningSchema>> = ({ headline, xAxisLabel, yAxisLabel, competitors }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const axisP = usePresetSpring(frame, 0, 'swissCrisp', 24);
  const pulse = 1 + 0.14 * Math.sin(frame * 0.15);

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 24 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.78, fontWeight: 800 }}>{headline}</h2>
      <div style={{ position: 'relative', flex: 1 }}>
        <svg viewBox="0 0 1000 560" style={{ width: '100%', height: '100%' }}>
          <line x1={500 - 440 * axisP} y1={280} x2={500 + 440 * axisP} y2={280} stroke={brand.colors.border} strokeWidth={2} />
          <line x1={500} y1={280 - 240 * axisP} x2={500} y2={280 + 240 * axisP} stroke={brand.colors.border} strokeWidth={2} />
          <text x={930} y={268} fill={brand.colors.textSecondary} fontSize={18} textAnchor="end">{xAxisLabel}</text>
          <text x={516} y={56} fill={brand.colors.textSecondary} fontSize={18}>{yAxisLabel}</text>
          {competitors.map((c, idx) => {
            const p = usePresetSpring(frame, c.isSelf ? 40 : 14 + idx * 6, c.isSelf ? 'nikePunchy' : 'appleKeynote');
            const cx = 80 + c.x * 840;
            const cy = 510 - c.y * 440;
            return (
              <g key={c.name} opacity={p}>
                {c.isSelf && <circle cx={cx} cy={cy} r={34 * pulse} fill={brand.colors.accent} opacity={0.22} />}
                <circle cx={cx} cy={cy} r={c.isSelf ? 18 : 11} fill={c.isSelf ? brand.colors.accent : brand.colors.textSecondary} />
                <text x={cx} y={cy - 26} fill={c.isSelf ? brand.colors.textPrimary : brand.colors.textSecondary} fontSize={c.isSelf ? 24 : 18} fontWeight={c.isSelf ? 800 : 500} textAnchor="middle">
                  {c.name}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
    </AbsoluteFill>
  );
};

export const SlideMarketPositioning: React.FC<z.infer<typeof SlideMarketPositioningSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
