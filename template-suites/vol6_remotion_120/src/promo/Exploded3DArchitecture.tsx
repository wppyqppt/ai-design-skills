/**
 * R43 | 硬件 / 架构 3D 爆炸分层拆解宣传片 (<Exploded3DArchitecture>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const Exploded3DArchitectureSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  layers: z.array(z.string()).default(['光学玻璃面板 · 0.8mm', '核心算力阵列 · 4nm', '散热均热板 · 铜石墨烯', '航空铝一体机身']),
});

const Inner: React.FC<z.infer<typeof Exploded3DArchitectureSchema>> = ({ layers }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const spread = Math.sin(Math.min(Math.PI, (frame / 120) * Math.PI));

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', perspective: 1400 }}>
      <div style={{ position: 'relative', width: 520, height: 340, transformStyle: 'preserve-3d', transform: 'rotateX(52deg) rotateZ(-28deg)' }}>
        {layers.map((label, i) => {
          const zOffset = (layers.length / 2 - i) * 90 * spread;
          return (
            <div
              key={label}
              style={{
                position: 'absolute',
                inset: 0,
                borderRadius: 24,
                border: `2px solid ${i === 0 ? brand.colors.accent : brand.colors.border}`,
                background: i === 0 ? 'rgba(59,130,246,0.22)' : brand.colors.surface,
                transform: `translateZ(${zOffset}px)`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 26,
                fontWeight: 700,
                boxShadow: '0 20px 50px rgba(0,0,0,0.35)',
              }}
            >
              {label}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Exploded3DArchitecture: React.FC<z.infer<typeof Exploded3DArchitectureSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
