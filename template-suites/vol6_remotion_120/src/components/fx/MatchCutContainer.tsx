/**
 * R118 | <MatchCutContainer> 共享元素几何匹配剪辑组件
 */
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { usePresetSpring } from '../../core/motionPresets';

export interface RectSpec {
  x: number;
  y: number;
  w: number;
  h: number;
  radius: number;
}

export const MatchCutContainer: React.FC<{
  from: RectSpec;
  to: RectSpec;
  startFrame?: number;
  children: React.ReactNode;
}> = ({ from, to, startFrame = 0, children }) => {
  const frame = useCurrentFrame();
  const p = usePresetSpring(frame, startFrame, 'appleKeynote', 18);
  const lerp = (a: number, b: number) => a + (b - a) * p;

  return (
    <div
      style={{
        position: 'absolute',
        left: lerp(from.x, to.x),
        top: lerp(from.y, to.y),
        width: lerp(from.w, to.w),
        height: lerp(from.h, to.h),
        borderRadius: lerp(from.radius, to.radius),
        overflow: 'hidden',
      }}
    >
      {children}
    </div>
  );
};
