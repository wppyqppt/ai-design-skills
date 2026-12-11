import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { deterministicNoise } from "../shared/motion";

export interface OrganicHandheldProps {
  children: React.ReactNode;
  amplitudePx?: number;
  amplitudeDeg?: number;
  speed?: number;
  seed?: number;
}

/** R149｜有机模拟手持摄影微晃（<OrganicHandheld>） */
export const OrganicHandheld: React.FC<OrganicHandheldProps> = ({
  children,
  amplitudePx = 2.0,
  amplitudeDeg = 0.25,
  speed = 1.0,
  seed = 11,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame / fps) * speed;

  const tx = deterministicNoise(t, seed) * amplitudePx;
  const ty = deterministicNoise(t * 0.92, seed + 5) * amplitudePx;
  const rot = deterministicNoise(t * 0.68, seed + 13) * amplitudeDeg;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) rotate(${rot.toFixed(3)}deg) scale(1.012)`,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
