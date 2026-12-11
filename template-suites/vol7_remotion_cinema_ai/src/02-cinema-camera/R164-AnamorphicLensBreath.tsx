import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export interface AnamorphicLensBreathProps {
  triggerFrame?: number;
  durationInFrames?: number;
  color?: string;
  verticalPosition?: string;
}

/** R164｜变形宽银幕眩光呼吸（<AnamorphicLensBreath>） */
export const AnamorphicLensBreath: React.FC<AnamorphicLensBreathProps> = ({
  triggerFrame = 12,
  durationInFrames = 32,
  color = "#38BDF8",
  verticalPosition = "50%",
}) => {
  const frame = useCurrentFrame();
  const mid = triggerFrame + durationInFrames * 0.35;
  const intensity = interpolate(
    frame,
    [triggerFrame, mid, triggerFrame + durationInFrames],
    [0, 0.72, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  if (intensity <= 0.005) return null;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "screen" }}>
      <div
        style={{
          position: "absolute",
          top: verticalPosition,
          left: "5%",
          right: "5%",
          height: 3,
          background: `linear-gradient(90deg, transparent 0%, ${color} 50%, transparent 100%)`,
          boxShadow: `0 0 28px 6px ${color}`,
          opacity: intensity,
          transform: `scaleX(${0.5 + intensity * 0.7})`,
        }}
      />
    </AbsoluteFill>
  );
};
