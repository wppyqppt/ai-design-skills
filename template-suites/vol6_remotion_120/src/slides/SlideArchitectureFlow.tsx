/**
 * R25 | 动态 PPT 10：系统架构三层泳道流动页 (<SlideArchitectureFlow>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlideArchitectureFlowSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('三层解耦架构：从数据接入到多端渲染'),
  layers: z.array(z.object({ title: z.string(), nodes: z.array(z.string()) })).default([
    { title: '接入层', nodes: ['Brand JSON', 'Whisper 字幕', 'DesignAssets 素材'] },
    { title: '核心引擎层', nodes: ['物理弹簧引擎', '虚拟摄像机', 'WebGL / SVG 渲染器'] },
    { title: '输出层', nodes: ['16:9 横屏大片', '9:16 社媒竖屏', '批量 CLI 矩阵'] },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideArchitectureFlowSchema>> = ({ headline, layers }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const dotPhase = (frame % 45) / 45;

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 28 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.8, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 22, flex: 1, justifyContent: 'center' }}>
        {layers.map((layer, lIdx) => {
          const p = usePresetSpring(frame, lIdx * 12, 'appleKeynote');
          return (
            <div key={layer.title} style={{ opacity: p, transform: `translateY(${(1 - p) * 24}px)` }}>
              <div style={{ fontSize: layout.bodySize * 0.9, color: brand.colors.accent, fontWeight: 700, marginBottom: 10 }}>
                {layer.title}
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: `repeat(${layer.nodes.length}, 1fr)`, gap: 18 }}>
                {layer.nodes.map((n, nIdx) => (
                  <LiquidGlassCard key={n} highlight={lIdx === 1 && nIdx === Math.floor(dotPhase * 3)} style={{ padding: 20, textAlign: 'center' }}>
                    <div style={{ fontSize: layout.bodySize * 1.05, fontWeight: 600 }}>{n}</div>
                  </LiquidGlassCard>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SlideArchitectureFlow: React.FC<z.infer<typeof SlideArchitectureFlowSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
