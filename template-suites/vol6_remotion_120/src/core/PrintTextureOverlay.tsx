/**
 * R10 | 物理印刷叠层后处理组件 (<PrintTextureOverlay>)
 * Deterministic per-frame jittered film grain, washi fiber, light leak, and contour overlays.
 */
import React from 'react';
import { random, useCurrentFrame } from 'remotion';
import { z } from 'zod';

export const TextureKindSchema = z.enum(['film-grain', 'washi-fiber', 'light-leak', 'contour']);
export type TextureKind = z.infer<typeof TextureKindSchema>;

export const PrintTextureOverlay: React.FC<{
  kind?: TextureKind;
  opacity?: number;
}> = ({ kind = 'film-grain', opacity = 0.14 }) => {
  const frame = useCurrentFrame();
  const jitterX = (random(`grain-x-${frame}`) - 0.5) * 24;
  const jitterY = (random(`grain-y-${frame}`) - 0.5) * 24;

  const blendMap: Record<TextureKind, React.CSSProperties['mixBlendMode']> = {
    'film-grain': 'overlay',
    'washi-fiber': 'multiply',
    'light-leak': 'screen',
    contour: 'screen',
  };

  return (
    <div
      style={{
        position: 'absolute',
        inset: -32,
        pointerEvents: 'none',
        opacity,
        mixBlendMode: blendMap[kind],
        transform: `translate3d(${jitterX}px, ${jitterY}px, 0)`,
      }}
    >
      {kind === 'light-leak' ? (
        <div
          style={{
            width: '100%',
            height: '100%',
            background:
              'radial-gradient(circle at 82% 18%, rgba(255,140,66,0.75) 0%, rgba(255,70,120,0.25) 35%, transparent 65%)',
          }}
        />
      ) : (
        <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id={`tex-${kind}`}>
              <feTurbulence
                type="fractalNoise"
                baseFrequency={kind === 'washi-fiber' ? '0.04 0.45' : '0.82'}
                numOctaves={kind === 'contour' ? 2 : 3}
                seed={frame % 97}
              />
              <feColorMatrix type="saturate" values="0" />
            </filter>
          </defs>
          <rect width="100%" height="100%" filter={`url(#tex-${kind})`} />
        </svg>
      )}
    </div>
  );
};
