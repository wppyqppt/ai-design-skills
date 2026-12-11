/**
 * R112 | <SimulatedCursor> 拟真平滑鼠标指针组件
 */
import React from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';
import { useBrand } from '../../core/brandTokens';

export interface CursorPoint {
  frame: number;
  x: number;
  y: number;
  click?: boolean;
}

export const SimulatedCursor: React.FC<{ points: CursorPoint[] }> = ({ points }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  if (points.length === 0) return null;

  const sorted = [...points].sort((a, b) => a.frame - b.frame);
  let x = sorted[0].x;
  let y = sorted[0].y;

  for (let i = 0; i < sorted.length - 1; i++) {
    const a = sorted[i];
    const b = sorted[i + 1];
    if (frame >= a.frame && frame <= b.frame) {
      const t = interpolate(frame, [a.frame, b.frame], [0, 1], { easing: Easing.inOut(Easing.cubic) });
      x = a.x + (b.x - a.x) * t;
      y = a.y + (b.y - a.y) * t;
      break;
    } else if (frame > b.frame) {
      x = b.x;
      y = b.y;
    }
  }

  const clickPt = sorted.find((p) => p.click && frame >= p.frame && frame <= p.frame + 16);
  const clickProgress = clickPt ? (frame - clickPt.frame) / 16 : 0;
  const cursorScale = clickPt && frame - clickPt.frame < 6 ? 0.85 : 1;

  return (
    <div style={{ position: 'absolute', left: x, top: y, pointerEvents: 'none', zIndex: 999 }}>
      {clickPt && (
        <div
          style={{
            position: 'absolute',
            left: -24,
            top: -24,
            width: 48,
            height: 48,
            borderRadius: 999,
            border: `3px solid ${brand.colors.accent}`,
            transform: `scale(${0.4 + clickProgress * 1.4})`,
            opacity: 1 - clickProgress,
          }}
        />
      )}
      <svg width={32} height={32} viewBox="0 0 24 24" style={{ transform: `scale(${cursorScale})`, filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.4))' }}>
        <path d="M4 2 L20 12 L13 14 L10 21 Z" fill="#FFFFFF" stroke="#0F172A" strokeWidth={1.6} />
      </svg>
    </div>
  );
};
