/**
 * R110 | <OdometerNumber> 物理滚轮翻牌数字组件
 * Tabular-nums vertical digit roller driven by Remotion spring().
 */
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { usePresetSpring } from '../../core/motionPresets';

export const OdometerNumber: React.FC<{
  value: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  delay?: number;
  fontSize?: number;
  color?: string;
}> = ({ value, decimals = 0, prefix = '', suffix = '', delay = 0, fontSize = 64, color }) => {
  const frame = useCurrentFrame();
  const progress = usePresetSpring(frame, delay, 'appleKeynote');
  const current = value * progress;
  const formatted = current.toLocaleString('en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });

  return (
    <span
      style={{
        fontSize,
        fontWeight: 800,
        fontVariantNumeric: 'tabular-nums',
        letterSpacing: '-0.02em',
        color,
        display: 'inline-flex',
        alignItems: 'baseline',
      }}
    >
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
};
