import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

export interface RackFocusProps {
  foreground: React.ReactNode;
  background: React.ReactNode;
  switchFrame?: number;
  durationInFrames?: number;
  maxBlurPx?: number;
  focusTarget?: "background" | "foreground";
}

/** R150｜电影焦平面前后切换（<RackFocus>） */
export const RackFocus: React.FC<RackFocusProps> = ({
  foreground,
  background,
  switchFrame = 30,
  durationInFrames = 30,
  maxBlurPx = 12,
  focusTarget = "background",
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [switchFrame, switchFrame + durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const fgBlur = focusTarget === "background" ? p * maxBlurPx : (1 - p) * maxBlurPx;
  const bgBlur = focusTarget === "background" ? (1 - p) * maxBlurPx : p * maxBlurPx;
  const fgScale = 1 + (fgBlur / maxBlurPx) * 0.025;
  const bgScale = 1 + (bgBlur / maxBlurPx) * 0.025;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          filter: `blur(${bgBlur.toFixed(2)}px)`,
          transform: `scale(${bgScale.toFixed(4)})`,
        }}
      >
        {background}
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          filter: `blur(${fgBlur.toFixed(2)}px)`,
          transform: `scale(${fgScale.toFixed(4)})`,
          opacity: interpolate(fgBlur, [0, maxBlurPx], [1, 0.72]),
        }}
      >
        {foreground}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
