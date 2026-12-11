import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface SpatialOrigamiProps {
  frontFace: React.ReactNode;
  rightFace: React.ReactNode;
  startFrame?: number;
  durationInFrames?: number;
}

/** R155｜画中画空间折纸转换（<SpatialOrigami>） */
export const SpatialOrigami: React.FC<SpatialOrigamiProps> = ({
  frontFace,
  rightFace,
  startFrame = 30,
  durationInFrames = 24,
}) => {
  const frame = useCurrentFrame();
  const { width } = useVideoConfig();
  const p = interpolate(frame, [startFrame, startFrame + durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const angle = -90 * p;
  const halfW = width / 2;

  return (
    <AbsoluteFill style={{ perspective: `${width * 1.4}px`, overflow: "hidden", backgroundColor: "#05070D" }}>
      <AbsoluteFill
        style={{
          transformStyle: "preserve-3d",
          transform: `translateZ(-${halfW}px) rotateY(${angle}deg)`,
        }}
      >
        <AbsoluteFill style={{ transform: `translateZ(${halfW}px)`, backfaceVisibility: "hidden" }}>
          {frontFace}
          <AbsoluteFill style={{ backgroundColor: `rgba(0,0,0,${(p * 0.48).toFixed(3)})`, pointerEvents: "none" }} />
        </AbsoluteFill>
        <AbsoluteFill style={{ transform: `rotateY(90deg) translateZ(${halfW}px)`, backfaceVisibility: "hidden" }}>
          {rightFace}
          <AbsoluteFill style={{ backgroundColor: `rgba(0,0,0,${((1 - p) * 0.48).toFixed(3)})`, pointerEvents: "none" }} />
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
