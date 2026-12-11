/**
 * R108 | <DoodleCallout> 手绘圈注与箭头强调层组件
 */
import React from 'react';
import { useBrand } from '../../core/brandTokens';
import { SvgDrawPath } from './SvgDrawPath';

export const DoodleCallout: React.FC<{
  variant?: 'circle' | 'underline';
  startFrame?: number;
  color?: string;
  children: React.ReactNode;
}> = ({ variant = 'circle', startFrame = 15, color, children }) => {
  const brand = useBrand();
  const stroke = color ?? brand.colors.accent;
  const d =
    variant === 'underline'
      ? 'M 6 88 Q 150 76 294 86'
      : 'M 24 52 C 18 14, 282 10, 284 52 C 286 92, 16 94, 34 46';

  return (
    <span style={{ position: 'relative', display: 'inline-block', padding: '6px 14px' }}>
      {children}
      <svg
        viewBox="0 0 300 100"
        preserveAspectRatio="none"
        style={{ position: 'absolute', inset: -6, width: 'calc(100% + 12px)', height: 'calc(100% + 12px)', pointerEvents: 'none' }}
      >
        <SvgDrawPath d={d} pathLength={720} startFrame={startFrame} durationFrames={22} stroke={stroke} strokeWidth={5} />
      </svg>
    </span>
  );
};
