/**
 * R12 | 确定性伪随机粒子发射器 (<DeterministicParticles>)
 * Purely deterministic particle physics using Remotion random(seed).
 */
import React, { useMemo } from 'react';
import { random, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';

export const ParticlePresetSchema = z.enum(['dust', 'snow', 'petals', 'stars', 'confetti']);
export type ParticlePreset = z.infer<typeof ParticlePresetSchema>;

interface Particle {
  x0: number;
  y0: number;
  vx: number;
  vy: number;
  size: number;
  depth: number;
  rot0: number;
  vRot: number;
  color: string;
}

const PALETTES: Record<ParticlePreset, string[]> = {
  dust: ['rgba(255,255,255,0.45)', 'rgba(200,220,255,0.35)'],
  snow: ['#FFFFFF', '#E2E8F0'],
  petals: ['#FDA4AF', '#FECDD3', '#FB7185'],
  stars: ['#FEF08A', '#FFFFFF', '#BAE6FD'],
  confetti: ['#3B82F6', '#10B981', '#F59E0B', '#F43F5E', '#A855F7'],
};

export const DeterministicParticles: React.FC<{
  preset?: ParticlePreset;
  count?: number;
  seed?: string;
}> = ({ preset = 'dust', count = 48, seed = 'vol6-particles' }) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  const particles = useMemo<Particle[]>(() => {
    const colors = PALETTES[preset];
    return Array.from({ length: count }, (_, i) => {
      const r = (k: string) => random(`${seed}-${preset}-${i}-${k}`);
      const depth = 0.4 + r('d') * 0.9;
      return {
        x0: r('x') * width,
        y0: r('y') * height,
        vx: (r('vx') - 0.5) * (preset === 'confetti' ? 140 : 40) * depth,
        vy: (preset === 'dust' || preset === 'stars' ? (r('vy') - 0.5) * 28 : 45 + r('vy') * 95) * depth,
        size: (preset === 'dust' ? 3 + r('s') * 4 : 6 + r('s') * 10) * depth,
        depth,
        rot0: r('rot') * 360,
        vRot: (r('vr') - 0.5) * 120,
        color: colors[Math.floor(r('c') * colors.length)],
      };
    });
  }, [preset, count, seed, width, height]);

  return (
    <svg width={width} height={height} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      {particles.map((p, i) => {
        const x = ((p.x0 + p.vx * t + Math.sin(t * 1.6 + i) * 18) % width + width) % width;
        const y = ((p.y0 + p.vy * t) % height + height) % height;
        const rot = p.rot0 + p.vRot * t;
        const alpha = preset === 'stars' ? 0.35 + 0.65 * Math.abs(Math.sin(t * 2.5 + i)) : 0.75 * p.depth;
        if (preset === 'confetti' || preset === 'petals') {
          return (
            <rect
              key={i}
              x={-p.size / 2}
              y={-p.size / 4}
              width={p.size}
              height={p.size * 0.55}
              rx={preset === 'petals' ? p.size * 0.4 : 2}
              fill={p.color}
              opacity={alpha}
              transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)})`}
            />
          );
        }
        return <circle key={i} cx={x} cy={y} r={p.size * 0.5} fill={p.color} opacity={alpha} />;
      })}
    </svg>
  );
};
