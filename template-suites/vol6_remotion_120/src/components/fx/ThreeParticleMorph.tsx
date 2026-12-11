/**
 * R102 | <ThreeParticleMorph> 3D 粒子文字重组组件
 * Deterministic curl-noise particle scatter & reform across a frame range.
 */
import React, { useMemo } from 'react';
import { Easing, interpolate, random, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { useBrand } from '../../core/brandTokens';

export const ThreeParticleMorphSchema = z.object({
  fromLabel: z.string().default('CODE'),
  toLabel: z.string().default('MOTION'),
  particleCount: z.number().int().min(100).max(2400).default(600),
  morphStartFrame: z.number().default(30),
  morphEndFrame: z.number().default(110),
});

export const ThreeParticleMorph: React.FC<z.infer<typeof ThreeParticleMorphSchema>> = ({
  fromLabel = 'CODE',
  toLabel = 'MOTION',
  particleCount = 600,
  morphStartFrame = 30,
  morphEndFrame = 110,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const brand = useBrand();

  const p = interpolate(frame, [morphStartFrame, morphEndFrame], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  const burst = Math.sin(p * Math.PI);

  const pts = useMemo(() => {
    return Array.from({ length: particleCount }, (_, i) => {
      const r = (k: string) => random(`morph-${i}-${k}`);
      return {
        x1: (r('x1') - 0.5) * width * 0.55,
        y1: (r('y1') - 0.5) * height * 0.22,
        x2: (r('x2') - 0.5) * width * 0.65,
        y2: (r('y2') - 0.5) * height * 0.24,
        cx: (r('cx') - 0.5) * width * 0.9,
        cy: (r('cy') - 0.5) * height * 0.75,
        z: 0.4 + r('z') * 1.1,
        size: 1.5 + r('s') * 3.2,
      };
    });
  }, [particleCount, width, height]);

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', overflow: 'hidden', background: brand.colors.bg }}>
      <svg width={width} height={height} style={{ position: 'absolute', inset: 0 }}>
        {pts.map((pt, idx) => {
          const x = width / 2 + pt.x1 * (1 - p) + pt.x2 * p + pt.cx * burst * 0.55;
          const y = height / 2 + pt.y1 * (1 - p) + pt.y2 * p + pt.cy * burst * 0.55;
          const op = 0.25 + 0.75 * burst;
          return <circle key={idx} cx={x} cy={y} r={pt.size * pt.z} fill={idx % 3 === 0 ? brand.colors.accentSecondary : brand.colors.accent} opacity={op} />;
        })}
      </svg>
      <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div
          style={{
            fontSize: width * 0.085,
            fontWeight: 800,
            letterSpacing: `${0.04 + burst * 0.22}em`,
            color: brand.colors.textPrimary,
            opacity: 1 - burst * 0.92,
            filter: `blur(${(burst * 8).toFixed(1)}px)`,
            fontFamily: brand.typography.display,
          }}
        >
          {p < 0.5 ? fromLabel : toLabel}
        </div>
      </div>
    </div>
  );
};
