/**
 * R20 | 动态 PPT 05：左右双栏痛点与解法对撞页 (<SlideProblemSolution>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlideProblemSolutionSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('从手工剪辑瓶颈到确定性代码产线'),
  problems: z.array(z.string()).default(['多画幅重复排版耗时耗力', '品牌色与字体极易走样', '数据更新后需整片重剪']),
  solutions: z.array(z.string()).default(['一套代码自动适配 4 种画幅', 'Brand Token 强制锁定视觉规范', 'JSON 驱动 1 分钟全量重渲染']),
});

const Inner: React.FC<z.infer<typeof SlideProblemSolutionSchema>> = ({ headline, problems, solutions }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const leftP = usePresetSpring(frame, 4, 'appleKeynote');
  const rightP = usePresetSpring(frame, 36, 'nikePunchy');

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 36 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.82, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: layout.isVertical ? '1fr' : '1fr 80px 1fr', alignItems: 'center', gap: 20, flex: 1 }}>
        <div style={{ opacity: leftP, transform: `translateX(${(1 - leftP) * -40}px)` }}>
          <LiquidGlassCard>
            <div style={{ color: brand.colors.negative, fontWeight: 800, fontSize: layout.h2Size, marginBottom: 20 }}>传统痛点</div>
            {problems.map((p, i) => (
              <div key={i} style={{ display: 'flex', gap: 12, marginBottom: 16, fontSize: layout.bodySize * 1.1, color: brand.colors.textSecondary }}>
                <span style={{ color: brand.colors.negative, fontWeight: 800 }}>✕</span>
                <span>{p}</span>
              </div>
            ))}
          </LiquidGlassCard>
        </div>

        {!layout.isVertical && (
          <div style={{ textAlign: 'center', fontSize: 44, color: brand.colors.accent, opacity: rightP, transform: `scale(${rightP})` }}>→</div>
        )}

        <div style={{ opacity: rightP, transform: `translateX(${(1 - rightP) * 50}px)` }}>
          <LiquidGlassCard highlight>
            <div style={{ color: brand.colors.positive, fontWeight: 800, fontSize: layout.h2Size, marginBottom: 20 }}>新一代解法</div>
            {solutions.map((s, i) => (
              <div key={i} style={{ display: 'flex', gap: 12, marginBottom: 16, fontSize: layout.bodySize * 1.1 }}>
                <span style={{ color: brand.colors.positive, fontWeight: 800 }}>✓</span>
                <span>{s}</span>
              </div>
            ))}
          </LiquidGlassCard>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const SlideProblemSolution: React.FC<z.infer<typeof SlideProblemSolutionSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
