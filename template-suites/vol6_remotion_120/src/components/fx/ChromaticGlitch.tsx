/**
 * R116 | <ChromaticGlitch> 克制红青色散微闪组件
 * Active strictly within [triggerFrame, triggerFrame + durationFrames]; 100% crisp outside.
 */
import React from 'react';
import { random, useCurrentFrame } from 'remotion';

export const ChromaticGlitch: React.FC<{
  triggerFrame?: number;
  durationFrames?: number;
  children: React.ReactNode;
}> = ({ triggerFrame = 30, durationFrames = 8, children }) => {
  const frame = useCurrentFrame();
  const active = frame >= triggerFrame && frame < triggerFrame + durationFrames;

  if (!active) return <>{children}</>;

  const shift = (random(`glitch-${frame}`) - 0.5) * 6;

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%' }}>
      <div style={{ position: 'absolute', inset: 0, transform: `translateX(${shift + 2}px)`, opacity: 0.75, filter: 'drop-shadow(-2px 0 0 rgba(255,0,80,0.8))' }}>
        {children}
      </div>
      <div style={{ position: 'absolute', inset: 0, transform: `translateX(${-shift - 2}px)`, opacity: 0.75, filter: 'drop-shadow(2px 0 0 rgba(0,240,255,0.8))', mixBlendMode: 'screen' }}>
        {children}
      </div>
    </div>
  );
};
