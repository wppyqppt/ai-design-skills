/**
 * R104 | <ThreeGlassPrism> 3D 透明水晶折射主视觉组件
 * Refractive crystal prism visual with specular sweep synced to frame.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { useBrand } from '../../core/brandTokens';

export const ThreeGlassPrismSchema = z.object({
  headline: z.string().default('PRISM ENGINE'),
  tiltSpeed: z.number().default(0.7),
});

export const ThreeGlassPrism: React.FC<z.infer<typeof ThreeGlassPrismSchema>> = ({
  headline = 'PRISM ENGINE',
  tiltSpeed = 0.7,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const brand = useBrand();
  const t = (frame / fps) * tiltSpeed;
  const rotY = Math.sin(t) * 28;
  const rotX = Math.cos(t * 0.8) * 14;
  const sheen = 50 + Math.sin(t * 1.6) * 40;

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', perspective: 1200 }}>
      <div style={{ position: 'absolute', fontSize: width * 0.09, fontWeight: 800, letterSpacing: '0.12em', color: brand.colors.textPrimary, opacity: 0.9 }}>
        {headline}
      </div>
      <div
        style={{
          width: Math.min(width, height) * 0.42,
          height: Math.min(width, height) * 0.42,
          borderRadius: 36,
          transform: `rotateX(${rotX}deg) rotateY(${rotY}deg) rotateZ(45deg)`,
          background: `linear-gradient(135deg, rgba(255,255,255,0.34) 0%, rgba(96,165,250,0.12) ${sheen}%, rgba(192,132,252,0.28) 100%)`,
          backdropFilter: 'blur(14px) saturate(160%)',
          border: '1.5px solid rgba(255,255,255,0.45)',
          boxShadow: '0 30px 90px rgba(0,0,0,0.45), inset 0 1px 18px rgba(255,255,255,0.35)',
        }}
      />
    </div>
  );
};
