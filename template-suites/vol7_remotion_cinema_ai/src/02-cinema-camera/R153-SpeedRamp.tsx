import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";

export interface SpeedRampProps {
  /** Render prop receiving remapped virtual frame and instantaneous speed multiplier */
  children: (remappedFrame: number, speedMultiplier: number) => React.ReactNode;
  slowStartRatio?: number;
  slowEndRatio?: number;
  fastMultiplier?: number;
  slowMultiplier?: number;
}

/** Compute S-curve remapped virtual frame */
export function remapSpeedFrame(
  frame: number,
  durationInFrames: number,
  slowStartRatio = 0.35,
  slowEndRatio = 0.68,
  fastMultiplier = 4.0,
  slowMultiplier = 0.2,
): { remappedFrame: number; speedMultiplier: number } {
  let virtual = 0;
  let currentSpeed = fastMultiplier;
  const steps = Math.max(1, Math.floor(frame));
  for (let i = 0; i < steps; i++) {
    const u = i / Math.max(1, durationInFrames);
    const inSlow = u >= slowStartRatio && u <= slowEndRatio;
    const blend = inSlow
      ? slowMultiplier
      : u < slowStartRatio
        ? fastMultiplier - (fastMultiplier - slowMultiplier) * Math.pow(u / Math.max(0.01, slowStartRatio), 3)
        : slowMultiplier + (fastMultiplier - slowMultiplier) * Math.pow((u - slowEndRatio) / Math.max(0.01, 1 - slowEndRatio), 3);
    currentSpeed = blend;
    virtual += blend;
  }
  return { remappedFrame: virtual, speedMultiplier: currentSpeed };
}

/** R153｜电影级变速抽帧（<SpeedRamp>） */
export const SpeedRamp: React.FC<SpeedRampProps> = ({
  children,
  slowStartRatio = 0.35,
  slowEndRatio = 0.68,
  fastMultiplier = 4.0,
  slowMultiplier = 0.2,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const { remappedFrame, speedMultiplier } = remapSpeedFrame(
    frame,
    durationInFrames,
    slowStartRatio,
    slowEndRatio,
    fastMultiplier,
    slowMultiplier,
  );
  return <>{children(remappedFrame, speedMultiplier)}</>;
};
