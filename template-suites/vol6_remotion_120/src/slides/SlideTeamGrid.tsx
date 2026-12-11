/**
 * R28 | 动态 PPT 13：核心团队与嘉宾介绍页 (<SlideTeamGrid>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlideTeamGridSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('核心研发与设计团队'),
  members: z.array(z.object({ name: z.string(), role: z.string(), bio: z.string() })).default([
    { name: '成员 A', role: '创始人 · 架构负责人', bio: '前头部视觉引擎架构师，10 年图形学经验' },
    { name: '成员 B', role: '设计总监 · 动效体系', bio: '主导多款旗舰级设计系统与发布会视觉' },
    { name: '成员 C', role: '工程负责人 · 渲染管线', bio: '分布式云渲染与高并发视频编解码专家' },
  ]),
});

const Inner: React.FC<z.infer<typeof SlideTeamGridSchema>> = ({ headline, members }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 36 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.82, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: `repeat(${layout.isVertical ? 1 : members.length}, 1fr)`, gap: 28, flex: 1 }}>
        {members.map((m, i) => {
          const p = usePresetSpring(frame, 8 + i * 8, 'appleKeynote');
          return (
            <div key={m.name} style={{ opacity: p, transform: `translateY(${(1 - p) * 36}px)` }}>
              <LiquidGlassCard style={{ height: '100%' }}>
                <div
                  style={{
                    width: 88,
                    height: 88,
                    borderRadius: 999,
                    background: `linear-gradient(135deg, ${brand.colors.accent}, ${brand.colors.accentSecondary})`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 32,
                    fontWeight: 800,
                    color: '#FFFFFF',
                    marginBottom: 20,
                  }}
                >
                  {m.name.slice(0, 1)}
                </div>
                <div style={{ fontSize: layout.h2Size * 0.9, fontWeight: 700 }}>{m.name}</div>
                <div style={{ fontSize: layout.bodySize, color: brand.colors.accent, marginTop: 6, marginBottom: 14 }}>{m.role}</div>
                <div style={{ fontSize: layout.bodySize * 0.95, color: brand.colors.textSecondary, lineHeight: 1.5 }}>{m.bio}</div>
              </LiquidGlassCard>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SlideTeamGrid: React.FC<z.infer<typeof SlideTeamGridSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
