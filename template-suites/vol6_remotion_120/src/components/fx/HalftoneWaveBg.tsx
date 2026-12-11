/**
 * R114 | <HalftoneWaveBg> 动态半调网点波浪背景组件
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { useBrand } from '../../core/brandTokens';

export const HalftoneWaveBg: React.FC<{
  cols?: number;
  rows?: number;
  risoDual?: boolean;
}> = ({ cols = 28, rows = 16, risoDual = false }) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const brand = useBrand();
  const t = (frame / fps) * 2.2;
  const dx = width / (cols + 1);
  const dy = height / (rows + 1);

  return (
    <svg width={width} height={height} style={{ position: 'absolute', inset: 0 }}>
      {Array.from({ length: rows }, (_, r) =>
        Array.from({ length: cols }, (_, c) => {
          const wave = 0.5 + 0.5 * Math.sin(c * 0.35 + r * 0.25 + t);
          const rad = 2 + wave * Math.min(dx, dy) * 0.28;
          const cx = (c + 1) * dx;
          const cy = (r + 1) * dy;
          return (
            <g key={`${r}-${c}`}>
              <circle cx={cx} cy={cy} r={rad} fill={brand.colors.accent} opacity={0.35} />
              {risoDual && <circle cx={cx + 4} cy={cy - 3} r={rad * 0.85} fill={brand.colors.negative} opacity={0.25} />}
            </g>
          );
        })
      )}
    </svg>
  );
};
