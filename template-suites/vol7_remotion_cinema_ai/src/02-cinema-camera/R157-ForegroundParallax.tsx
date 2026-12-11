import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface ForegroundParallaxProps {
  children: React.ReactNode;
  speedMultiplier?: number;
  blurPx?: number;
  tintColor?: string;
}

/** R157｜前景虚化遮挡视差（<ForegroundParallax>） */
export const ForegroundParallax: React.FC<ForegroundParallaxProps> = ({
  children,
  speedMultiplier = 2.2,
  blurPx = 14,
  tintColor = "rgba(7, 10, 18, 0.72)",
}) => {
  const frame = useCurrentFrame();
  const { width, durationInFrames } = useVideoConfig();
  const x = interpolate(
    frame,
    [0, Math.max(1, durationInFrames)],
    [width * 1.15, -width * 0.65 * speedMultiplier],
  );

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {children}
      <div
        style={{
          position: "absolute",
          top: "-10%",
          left: 0,
          width: width * 0.24,
          height: "120%",
          background: `linear-gradient(105deg, transparent 0%, ${tintColor} 35%, ${tintColor} 70%, transparent 100%)`,
          filter: `blur(${blurPx}px)`,
          transform: `translateX(${x}px) skewX(-8deg)`,
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
