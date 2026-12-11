import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { beatPulse } from "../shared/motion";

export interface BreathingVignetteProps {
  children: React.ReactNode;
  bpm?: number;
  baseDarkness?: number;
  pulseBoost?: number;
}

/** R163｜暗角呼吸聚焦（<BreathingVignette>） */
export const BreathingVignette: React.FC<BreathingVignetteProps> = ({
  children,
  bpm = 96,
  baseDarkness = 0.25,
  pulseBoost = 0.15,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pulse = beatPulse(frame, bpm, fps);
  const alpha = Math.min(0.75, baseDarkness + pulse * pulseBoost);

  return (
    <AbsoluteFill>
      {children}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at center, transparent 48%, rgba(0,0,0,${alpha.toFixed(3)}) 100%)`,
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
