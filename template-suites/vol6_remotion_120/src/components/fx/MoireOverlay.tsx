/**
 * R115 | <MoireOverlay> 莫尔条纹干涉动效层组件
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';

export const MoireOverlay: React.FC<{ stroke?: string; opacity?: number }> = ({
  stroke = 'rgba(255,255,255,0.22)',
  opacity = 0.5,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const angle = Math.sin((frame / fps) * 0.5) * 6;
  const rings = Array.from({ length: 24 }, (_, i) => (i + 1) * 32);

  return (
    <svg width={width} height={height} style={{ position: 'absolute', inset: 0, pointerEvents: 'none', opacity }}>
      <g transform={`translate(${width / 2}, ${height / 2})`}>
        {rings.map((r) => (
          <circle key={`a-${r}`} r={r} fill="none" stroke={stroke} strokeWidth={1.2} />
        ))}
      </g>
      <g transform={`translate(${width / 2 + Math.sin(frame * 0.04) * 28}, ${height / 2}) rotate(${angle})`}>
        {rings.map((r) => (
          <circle key={`b-${r}`} r={r} fill="none" stroke={stroke} strokeWidth={1.2} />
        ))}
      </g>
    </svg>
  );
};
