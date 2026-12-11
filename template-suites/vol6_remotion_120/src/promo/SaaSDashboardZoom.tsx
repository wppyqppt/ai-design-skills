/**
 * R41 | SaaS 仪表盘局部放大与拟真指针点击片 (<SaaSDashboardZoom>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { VirtualCamera } from '../core/VirtualCamera';
import { SimulatedCursor } from '../components/fx/SimulatedCursor';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const SaaSDashboardZoomSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  dashboardTitle: z.string().default('Revenue Analytics Workspace'),
});

const Inner: React.FC<z.infer<typeof SaaSDashboardZoomSchema>> = ({ dashboardTitle }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const clicked = frame >= 46;

  return (
    <AbsoluteFill>
      <VirtualCamera
        keyframes={[
          { frame: 0, x: 0, y: 0, zoom: 1, rotate: 0 },
          { frame: 45, x: 0, y: 0, zoom: 1, rotate: 0 },
          { frame: 85, x: 240, y: -120, zoom: 1.65, rotate: 0 },
        ]}
      >
        <div style={{ padding: 72, height: '100%', display: 'flex', flexDirection: 'column', gap: 24 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2 style={{ margin: 0, fontSize: 36 }}>{dashboardTitle}</h2>
            <div style={{ padding: '12px 26px', borderRadius: 10, backgroundColor: clicked ? brand.colors.positive : brand.colors.accent, color: '#FFF', fontWeight: 700 }}>
              {clicked ? '✓ 报表已生成' : '生成智能洞察'}
            </div>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 22, flex: 1 }}>
            <LiquidGlassCard><div style={{ fontSize: 22 }}>月度 ARR</div><div style={{ fontSize: 54, fontWeight: 800, marginTop: 12 }}>$2.4M</div></LiquidGlassCard>
            <LiquidGlassCard highlight={clicked}><div style={{ fontSize: 22 }}>转化率提升</div><div style={{ fontSize: 54, fontWeight: 800, marginTop: 12, color: brand.colors.positive }}>{clicked ? '+38.4%' : '+24.1%'}</div></LiquidGlassCard>
            <LiquidGlassCard><div style={{ fontSize: 22 }}>活跃席位</div><div style={{ fontSize: 54, fontWeight: 800, marginTop: 12 }}>14,920</div></LiquidGlassCard>
          </div>
        </div>
        <SimulatedCursor points={[{ frame: 0, x: 420, y: 540 }, { frame: 42, x: 1680, y: 102, click: true }, { frame: 90, x: 1120, y: 420 }]} />
      </VirtualCamera>
    </AbsoluteFill>
  );
};

export const SaaSDashboardZoom: React.FC<z.infer<typeof SaaSDashboardZoomSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
