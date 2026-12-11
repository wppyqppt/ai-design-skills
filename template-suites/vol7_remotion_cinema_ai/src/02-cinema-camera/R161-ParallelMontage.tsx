import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

export interface ParallelMontageProps {
  storyA: React.ReactNode;
  storyB: React.ReactNode;
  unifiedClimax: React.ReactNode;
  mergeFrame?: number;
  mergeDuration?: number;
  orientation?: "horizontal" | "vertical";
}

/** R161｜双屏平行蒙太奇（<ParallelMontage>） */
export const ParallelMontage: React.FC<ParallelMontageProps> = ({
  storyA,
  storyB,
  unifiedClimax,
  mergeFrame = 90,
  mergeDuration = 20,
  orientation = "horizontal",
}) => {
  const frame = useCurrentFrame();
  const mergeProgress = interpolate(frame, [mergeFrame, mergeFrame + mergeDuration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const isHorizontal = orientation === "horizontal";

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#05070D" }}>
      {mergeProgress < 1 ? (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: isHorizontal ? "row" : "column",
            gap: interpolate(mergeProgress, [0, 1], [6, 0]),
            opacity: 1 - mergeProgress,
          }}
        >
          <div style={{ flex: 1, position: "relative", overflow: "hidden" }}>{storyA}</div>
          <div style={{ flex: 1, position: "relative", overflow: "hidden" }}>{storyB}</div>
        </AbsoluteFill>
      ) : null}
      {mergeProgress > 0 ? (
        <AbsoluteFill style={{ opacity: mergeProgress }}>{unifiedClimax}</AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
