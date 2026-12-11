/**
 * R109 | <LiquidGlassCard> 光学磨砂玻璃卡片组件
 */
import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { useBrand } from '../../core/brandTokens';

export const LiquidGlassCard: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
  highlight?: boolean;
  sheenDelay?: number;
}> = ({ children, style, highlight = false, sheenDelay = 12 }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const sheenPos = interpolate(frame - sheenDelay, [0, 36], [-120, 220], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const isDark = brand.mode === 'dark';

  return (
    <div
      style={{
        position: 'relative',
        overflow: 'hidden',
        borderRadius: brand.radii.card,
        padding: 28,
        background: isDark
          ? 'linear-gradient(180deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0.03) 100%)'
          : 'linear-gradient(180deg, rgba(255,255,255,0.92) 0%, rgba(255,255,255,0.72) 100%)',
        border: `1px solid ${highlight ? brand.colors.accent : brand.colors.border}`,
        boxShadow: highlight
          ? `0 20px 50px rgba(0,0,0,0.32), 0 0 0 1px ${brand.colors.accent}`
          : '0 16px 40px rgba(0,0,0,0.18)',
        backdropFilter: 'blur(18px)',
        ...style,
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          pointerEvents: 'none',
          background: `linear-gradient(115deg, transparent ${sheenPos - 25}%, rgba(255,255,255,0.16) ${sheenPos}%, transparent ${sheenPos + 25}%)`,
        }}
      />
      <div style={{ position: 'relative', zIndex: 1 }}>{children}</div>
    </div>
  );
};
