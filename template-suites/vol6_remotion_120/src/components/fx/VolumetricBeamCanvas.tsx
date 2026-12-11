/**
 * R105 | <VolumetricBeamCanvas> 舞台体积光束与浮尘组件
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { DeterministicParticles } from '../../core/DeterministicParticles';

export const VolumetricBeamCanvasSchema = z.object({
  angleDeg: z.number().default(-22),
  color: z.string().default('rgba(147, 197, 253, 0.24)'),
  intensity: z.number().min(0).max(1).default(0.75),
});

export const VolumetricBeamCanvas: React.FC<z.infer<typeof VolumetricBeamCanvasSchema>> = ({
  angleDeg = -22,
  color = 'rgba(147, 197, 253, 0.24)',
  intensity = 0.75,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sway = Math.sin((frame / fps) * 0.7) * 4;

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none' }}>
      <div
        style={{
          position: 'absolute',
          top: '-25%',
          left: '15%',
          width: '70%',
          height: '150%',
          opacity: intensity,
          transformOrigin: 'top center',
          transform: `rotate(${angleDeg + sway}deg)`,
          background: `conic-gradient(from 165deg at 50% 0%, transparent 0deg, ${color} 16deg, transparent 34deg)`,
          filter: 'blur(26px)',
          mixBlendMode: 'screen',
        }}
      />
      <DeterministicParticles preset="dust" count={36} seed="volumetric-dust" />
    </div>
  );
};
