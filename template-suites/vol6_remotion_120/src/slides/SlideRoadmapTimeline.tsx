/**
 * R26 | 动态 PPT 11：产品路线图横向推进页 (<SlideRoadmapTimeline>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlideRoadmapTimelineSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('2026–2027 产品演进路线图'),
  milestones: z.array(z.object({ quarter: z.string(), title: z.string(), status: z.enum(['done', 'active', 'planned']) })).default([
    { quarter: 'Q1', title: '基础引擎与 Brand Token', status: 'done' },
    { quarter: 'Q2', title: '动态 PPT 20 套场景', status: 'done' },
    { quarter: 'Q3', title: '数据叙事与 3D 着色器', status: 'active' },
    { quarter: 'Q4', title: '多语种全自动云渲染', status: 'planned' },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideRoadmapTimelineSchema>> = ({ headline, milestones }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const trackP = usePresetSpring(frame, 4, 'swissCrisp', 32);

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, justifyContent: 'space-between' }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.82, fontWeight: 800 }}>{headline}</h2>
      <div style={{ position: 'relative', flex: 1, display: 'flex', alignItems: 'center' }}>
        <div style={{ position: 'absolute', left: 0, right: 0, height: 2, backgroundColor: brand.colors.border }}>
          <div style={{ width: `${trackP * 100}%`, height: '100%', backgroundColor: brand.colors.accent }} />
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: `repeat(${milestones.length}, 1fr)`, gap: 20, width: '100%', zIndex: 2 }}>
          {milestones.map((m, i) => {
            const p = usePresetSpring(frame, 10 + i * 8, 'appleKeynote');
            return (
              <div key={m.quarter} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: p, transform: `translateY(${(1 - p) * 28}px)` }}>
                <div
                  style={{
                    width: 28,
                    height: 28,
                    borderRadius: 999,
                    backgroundColor: m.status === 'planned' ? brand.colors.bg : brand.colors.accent,
                    border: `3px solid ${brand.colors.accent}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 14,
                    color: '#FFFFFF',
                    marginBottom: 20,
                  }}
                >
                  {m.status === 'done' ? '✓' : ''}
                </div>
                <LiquidGlassCard highlight={m.status === 'active'} style={{ width: '100%', padding: 20, textAlign: 'center' }}>
                  <div style={{ fontFamily: brand.typography.mono, color: brand.colors.accent, fontWeight: 700 }}>{m.quarter}</div>
                  <div style={{ marginTop: 8, fontSize: layout.bodySize * 1.05, fontWeight: 600 }}>{m.title}</div>
                </LiquidGlassCard>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const SlideRoadmapTimeline: React.FC<z.infer<typeof SlideRoadmapTimelineSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
