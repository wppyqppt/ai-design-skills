/**
 * R21 | 动态 PPT 06：三列 / 四列核心特性弹入页 (<SlideFeaturePillars>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';
import { SvgDrawPath } from '../components/fx/SvgDrawPath';

export const SlideFeaturePillarsSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('四大核心支柱构建企业级动效引擎'),
  pillars: z.array(z.object({ title: z.string(), desc: z.string() })).default([
    { title: '确定性物理引擎', desc: '全帧率精准复现，多线程渲染像素级一致。' },
    { title: 'Zod 实时调参', desc: 'Studio 右侧面板直接可视化修改文案与配色。' },
    { title: '本地素材联动', desc: '自动读取安全区遮罩、转场扫光与配乐音效。' },
    { title: '全平台多画幅', desc: '一次编写同步产出 16:9 / 9:16 / 1:1 / 4:5。' },
  ]),
});

const ICON_PATHS = [
  'M12 2 L20 7 L20 17 L12 22 L4 17 L4 7 Z',
  'M4 12 L10 18 L20 6',
  'M12 3 L14.8 9 L21 9.8 L16.5 14 L17.6 20.5 L12 17.4 L6.4 20.5 L7.5 14 L3 9.8 L9.2 9 Z',
  'M3 5 H21 V19 H3 Z M9 5 V19',
];

const Inner: React.FC<z.infer<typeof SlideFeaturePillarsSchema>> = ({ headline, pillars }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 36 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.82, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: `repeat(${layout.isVertical ? 1 : pillars.length}, 1fr)`, gap: 24, flex: 1, alignItems: 'stretch' }}>
        {pillars.map((item, idx) => {
          const p = usePresetSpring(frame, 10 + idx * 7, 'appleKeynote');
          return (
            <div key={idx} style={{ opacity: p, transform: `translateY(${(1 - p) * 36}px)` }}>
              <LiquidGlassCard style={{ height: '100%' }}>
                <svg width={44} height={44} viewBox="0 0 24 24" style={{ marginBottom: 20 }}>
                  <SvgDrawPath d={ICON_PATHS[idx % ICON_PATHS.length]} pathLength={120} startFrame={12 + idx * 7} durationFrames={24} stroke={brand.colors.accent} strokeWidth={2} />
                </svg>
                <div style={{ fontSize: layout.h2Size * 0.85, fontWeight: 700, marginBottom: 12 }}>{item.title}</div>
                <div style={{ fontSize: layout.bodySize, color: brand.colors.textSecondary, lineHeight: 1.5 }}>{item.desc}</div>
              </LiquidGlassCard>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SlideFeaturePillars: React.FC<z.infer<typeof SlideFeaturePillarsSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
