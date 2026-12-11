/**
 * R03 | 连续虚拟摄像机组件 (<VirtualCamera>)
 * Smooth Catmull-Rom spline camera movement with focus centering & velocity-linked motion blur.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';

export const CameraKeyframeSchema = z.object({
  frame: z.number(),
  x: z.number(),
  y: z.number(),
  zoom: z.number().min(0.2).max(6).default(1),
  rotate: z.number().default(0),
});
export type CameraKeyframe = z.infer<typeof CameraKeyframeSchema>;

function catmullRom(p0: number, p1: number, p2: number, p3: number, t: number): number {
  const t2 = t * t;
  const t3 = t2 * t;
  return (
    0.5 *
    (2 * p1 +
      (-p0 + p2) * t +
      (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
      (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
  );
}

function sampleKeyframes(keyframes: CameraKeyframe[], frame: number): CameraKeyframe {
  const sorted = [...keyframes].sort((a, b) => a.frame - b.frame);
  if (sorted.length === 0) return { frame, x: 0, y: 0, zoom: 1, rotate: 0 };
  if (frame <= sorted[0].frame) return sorted[0];
  if (frame >= sorted[sorted.length - 1].frame) return sorted[sorted.length - 1];

  let idx = 0;
  for (let i = 0; i < sorted.length - 1; i++) {
    if (frame >= sorted[i].frame && frame <= sorted[i + 1].frame) {
      idx = i;
      break;
    }
  }
  const k0 = sorted[Math.max(0, idx - 1)];
  const k1 = sorted[idx];
  const k2 = sorted[idx + 1];
  const k3 = sorted[Math.min(sorted.length - 1, idx + 2)];
  const span = Math.max(1, k2.frame - k1.frame);
  const t = (frame - k1.frame) / span;

  return {
    frame,
    x: catmullRom(k0.x, k1.x, k2.x, k3.x, t),
    y: catmullRom(k0.y, k1.y, k2.y, k3.y, t),
    zoom: Math.max(0.2, catmullRom(k0.zoom, k1.zoom, k2.zoom, k3.zoom, t)),
    rotate: catmullRom(k0.rotate, k1.rotate, k2.rotate, k3.rotate, t),
  };
}

export const VirtualCamera: React.FC<{
  keyframes: CameraKeyframe[];
  enableMotionBlur?: boolean;
  children: React.ReactNode;
}> = ({ keyframes, enableMotionBlur = true, children }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const cur = sampleKeyframes(keyframes, frame);
  const prev = sampleKeyframes(keyframes, Math.max(0, frame - 1));
  const speed = Math.hypot(cur.x - prev.x, cur.y - prev.y) + Math.abs(cur.zoom - prev.zoom) * 120;
  const blurPx = enableMotionBlur ? Math.min(4, speed * 0.03) : 0;

  return (
    <div style={{ width, height, overflow: 'hidden', position: 'relative' }}>
      <div
        style={{
          width: '100%',
          height: '100%',
          transformOrigin: '50% 50%',
          transform: `translate3d(${-cur.x}px, ${-cur.y}px, 0) scale(${cur.zoom}) rotate(${cur.rotate}deg)`,
          filter: blurPx > 0.15 ? `blur(${blurPx.toFixed(2)}px)` : undefined,
        }}
      >
        {children}
      </div>
    </div>
  );
};
