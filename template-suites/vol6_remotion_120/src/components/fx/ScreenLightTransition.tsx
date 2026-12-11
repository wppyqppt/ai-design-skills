/**
 * R117 | <ScreenLightTransition> 黑底光效无抠像转场组件
 * Overlays black-background optical sweeps with mix-blend-mode: screen aligned to peakFrame.
 */
import React from 'react';
import { OffthreadVideo, interpolate, staticFile, useCurrentFrame } from 'remotion';

export const ScreenLightTransition: React.FC<{
  videoPath?: string;
  peakFrame?: number;
  durationFrames?: number;
  accentColor?: string;
}> = ({ videoPath, peakFrame = 15, durationFrames = 30, accentColor = '#60A5FA' }) => {
  const frame = useCurrentFrame();
  const dist = Math.abs(frame - peakFrame);
  const intensity = interpolate(dist, [0, durationFrames / 2], [1, 0], { extrapolateRight: 'clamp' });

  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', mixBlendMode: 'screen', opacity: intensity }}>
      {videoPath ? (
        <OffthreadVideo src={staticFile(videoPath)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      ) : (
        <div
          style={{
            width: '100%',
            height: '100%',
            background: `radial-gradient(circle at 50% 50%, #FFFFFF 0%, ${accentColor} 35%, transparent 72%)`,
          }}
        />
      )}
    </div>
  );
};
