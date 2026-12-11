/**
 * R113 | <ParallaxPhotoCard> 2.5D 景深视差摄影卡片组件
 */
import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { useBrand } from '../../core/brandTokens';

export const ParallaxPhotoCard: React.FC<{
  title: string;
  caption?: string;
  bgGradient?: string;
  width?: number | string;
  height?: number | string;
}> = ({ title, caption, bgGradient = 'linear-gradient(135deg, #1E293B 0%, #0F172A 100%)', width = '100%', height = 420 }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const bgScale = interpolate(frame, [0, 120], [1.02, 1.12], { extrapolateRight: 'clamp' });
  const fgShift = interpolate(frame, [0, 120], [12, -16], { extrapolateRight: 'clamp' });
  const exposure = interpolate(frame, [0, 24], [0, 1], { extrapolateRight: 'clamp' });

  return (
    <div style={{ position: 'relative', width, height, borderRadius: brand.radii.card, overflow: 'hidden', opacity: exposure }}>
      <div style={{ position: 'absolute', inset: 0, background: bgGradient, transform: `scale(${bgScale})` }} />
      <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(0deg, rgba(0,0,0,0.72) 0%, transparent 60%)' }} />
      <div style={{ position: 'absolute', left: 32, right: 32, bottom: 28, transform: `translateY(${fgShift}px)` }}>
        <div style={{ fontSize: 32, fontWeight: 700, color: '#FFFFFF' }}>{title}</div>
        {caption && <div style={{ fontSize: 18, color: 'rgba(255,255,255,0.78)', marginTop: 6 }}>{caption}</div>}
      </div>
    </div>
  );
};
