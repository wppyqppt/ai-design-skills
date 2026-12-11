/**
 * R37 | Linear 风格 20 秒极速软件特性快剪 (<LinearSpeedPromo>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const LinearSpeedPromoSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  actions: z.array(z.object({ shortcut: z.string(), title: z.string(), latency: z.string() })).default([
    { shortcut: '⌘ K', title: '全局命令面板瞬时唤出', latency: '12ms' },
    { shortcut: '⌘ ⇧ P', title: '一键切换品牌视觉皮肤', latency: '8ms' },
    { shortcut: '⌘ ⏎', title: '批量渲染全平台视频矩阵', latency: '60fps' },
  ]),
});

const Inner: React.FC<z.infer<typeof LinearSpeedPromoSchema>> = ({ actions }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const idx = Math.min(actions.length - 1, Math.floor(frame / 75));
  const local = frame - idx * 75;
  const p = usePresetSpring(local, 0, 'nikePunchy');
  const item = actions[idx];

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', background: '#07090E' }}>
      <div style={{ width: '68%', transform: `scale(${0.92 + p * 0.08})`, opacity: p }}>
        <LiquidGlassCard highlight>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
            <span style={{ padding: '10px 20px', borderRadius: 10, backgroundColor: '#1E293B', fontFamily: brand.typography.mono, fontSize: 28, fontWeight: 700, color: '#FFF' }}>
              {item.shortcut}
            </span>
            <span style={{ fontFamily: brand.typography.mono, color: brand.colors.positive, fontSize: 24, fontWeight: 700 }}>{item.latency}</span>
          </div>
          <div style={{ fontSize: 52, fontWeight: 800 }}>{item.title}</div>
        </LiquidGlassCard>
      </div>
    </AbsoluteFill>
  );
};

export const LinearSpeedPromo: React.FC<z.infer<typeof LinearSpeedPromoSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
