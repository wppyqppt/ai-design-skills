/**
 * R24 | 动态 PPT 09：产品 3D 样机聚焦演示页 (<SlideProductMockup>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SlideProductMockupSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('直观可视化工作台，所见即所得'),
  highlights: z.array(z.string()).default(['实时参数面板秒级调优', '时间轴逐帧精准预览', '一键多画幅批量导出']),
});

const Inner: React.FC<z.infer<typeof SlideProductMockupSchema>> = ({ headline, highlights }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const activeIdx = Math.min(highlights.length - 1, Math.floor(frame / 40));
  const mockP = usePresetSpring(frame, 6, 'appleKeynote');

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, gap: 32 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.82, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: layout.isVertical ? '1fr' : '1fr 1.35fr', gap: 36, flex: 1, alignItems: 'center' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {highlights.map((h, i) => (
            <LiquidGlassCard key={i} highlight={i === activeIdx} style={{ opacity: i === activeIdx ? 1 : 0.45 }}>
              <div style={{ fontSize: layout.h2Size * 0.82, fontWeight: 700 }}>0{i + 1} · {h}</div>
            </LiquidGlassCard>
          ))}
        </div>
        <div
          style={{
            height: 440,
            borderRadius: 24,
            border: `1.5px solid ${brand.colors.border}`,
            background: brand.colors.surface,
            padding: 24,
            transform: `perspective(1200px) rotateY(${(1 - mockP) * -18 - 6}deg) scale(${0.92 + mockP * 0.08})`,
            boxShadow: '0 32px 80px rgba(0,0,0,0.45)',
            display: 'flex',
            flexDirection: 'column',
            gap: 16,
          }}
        >
          <div style={{ display: 'flex', gap: 8 }}>
            <span style={{ width: 12, height: 12, borderRadius: 99, background: '#FF5F56' }} />
            <span style={{ width: 12, height: 12, borderRadius: 99, background: '#FFBD2E' }} />
            <span style={{ width: 12, height: 12, borderRadius: 99, background: '#27C93F' }} />
          </div>
          <div style={{ flex: 1, borderRadius: 14, background: brand.colors.surfaceElevated, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: layout.h2Size, color: brand.colors.accent, fontWeight: 700 }}>
            Active Module: {highlights[activeIdx]}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const SlideProductMockup: React.FC<z.infer<typeof SlideProductMockupSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
