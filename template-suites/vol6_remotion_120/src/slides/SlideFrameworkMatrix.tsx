/**
 * R31 | 动态 PPT 16：SWOT / MECE 四宫格拆解页 (<SlideFrameworkMatrix>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlideFrameworkMatrixSchema = z.object({
  brandId: BrandIdSchema.default('consulting-light'),
  headline: z.string().default('战略定位 SWOT 矩阵分析'),
  quadrants: z.array(z.object({ code: z.string(), title: z.string(), points: z.array(z.string()) })).default([
    { code: 'S', title: '优势 Strengths', points: ['全代码确定性渲染', '120 套高复用模板库'] },
    { code: 'W', title: '劣势 Weaknesses', points: ['初期需配置本地素材路径', '复杂 3D 依赖 GPU 加速'] },
    { code: 'O', title: '机会 Opportunities', points: ['企业出海多语种批量视频', 'AI Agent 自动生成剧本'] },
    { code: 'T', title: '威胁 Threats', points: ['端到端视频生成模型演进', '平台画幅与安全区变更'] },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideFrameworkMatrixSchema>> = ({ headline, quadrants }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 28 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.8, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: layout.isVertical ? '1fr' : '1fr 1fr', gap: 22, flex: 1 }}>
        {quadrants.map((q, i) => {
          const p = usePresetSpring(frame, 8 + i * 9, 'appleKeynote');
          return (
            <div key={q.code} style={{ opacity: p, transform: `scale(${0.95 + p * 0.05})` }}>
              <LiquidGlassCard style={{ height: '100%' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 14 }}>
                  <span style={{ width: 38, height: 38, borderRadius: 8, backgroundColor: brand.colors.accent, color: '#FFF', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800 }}>{q.code}</span>
                  <span style={{ fontSize: layout.h2Size * 0.85, fontWeight: 700 }}>{q.title}</span>
                </div>
                {q.points.map((pt) => (
                  <div key={pt} style={{ fontSize: layout.bodySize, color: brand.colors.textSecondary, marginBottom: 8 }}>• {pt}</div>
                ))}
              </LiquidGlassCard>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SlideFrameworkMatrix: React.FC<z.infer<typeof SlideFrameworkMatrixSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
