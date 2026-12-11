/**
 * R107 | <SvgDrawPath> 通用 SVG 路径描边生长组件
 */
import React from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';

export const SvgDrawPath: React.FC<{
  d: string;
  pathLength?: number;
  startFrame?: number;
  durationFrames?: number;
  stroke?: string;
  strokeWidth?: number;
  fill?: string;
}> = ({
  d,
  pathLength = 400,
  startFrame = 0,
  durationFrames = 30,
  stroke = 'currentColor',
  strokeWidth = 3,
  fill = 'none',
}) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [startFrame, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  const fillOpacity = interpolate(frame, [startFrame + durationFrames * 0.7, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <path
      d={d}
      stroke={stroke}
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      fill={fill}
      fillOpacity={fill === 'none' ? 0 : fillOpacity}
      strokeDasharray={pathLength}
      strokeDashoffset={pathLength * (1 - progress)}
    />
  );
};
