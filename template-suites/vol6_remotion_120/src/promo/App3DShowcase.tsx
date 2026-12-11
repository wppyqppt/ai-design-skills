/**
 * R40 | App 3D 多机位手机交互流畅展演 (<App3DShowcase>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const App3DShowcaseSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  appTitle: z.string().default('FlowPay Mobile'),
  screens: z.tuple([z.string(), z.string(), z.string()]).default(['发现页', '一键支付', '账单洞察']),
});

const Inner: React.FC<z.infer<typeof App3DShowcaseSchema>> = ({ appTitle, screens }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const fan = interpolate(frame, [20, 70], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', perspective: 1400 }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative', height: 640, width: '100%' }}>
        {screens.map((s, i) => {
          const offset = (i - 1) * 320 * fan;
          const rotY = (i - 1) * -22 * fan;
          const scale = i === 1 ? 1 : 0.88;
          return (
            <div
              key={s}
              style={{
                position: 'absolute',
                width: 300,
                height: 600,
                borderRadius: 44,
                border: `4px solid ${brand.colors.border}`,
                background: i === 1 ? `linear-gradient(160deg, ${brand.colors.accent}, ${brand.colors.surface})` : brand.colors.surface,
                transform: `translateX(${offset}px) rotateY(${rotY}deg) scale(${scale})`,
                boxShadow: '0 30px 70px rgba(0,0,0,0.45)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: i === 1 ? 3 : 1,
              }}
            >
              <div style={{ fontSize: 18, opacity: 0.7 }}>{appTitle}</div>
              <div style={{ fontSize: 34, fontWeight: 800, marginTop: 12 }}>{s}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const App3DShowcase: React.FC<z.infer<typeof App3DShowcaseSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
