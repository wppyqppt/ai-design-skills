import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface AnamorphicLetterboxProps {
  children: React.ReactNode;
  closeFrame?: number;
  openFrame?: number;
  transitionFrames?: number;
  barColor?: string;
}

/** R158｜电影宽银幕黑边动态开合（<AnamorphicLetterbox>） */
export const AnamorphicLetterbox: React.FC<AnamorphicLetterboxProps> = ({
  children,
  closeFrame = 15,
  openFrame = 150,
  transitionFrames = 24,
  barColor = "#000000",
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const targetHeight = width / 2.39;
  const maxBarPx = Math.max(0, (height - targetHeight) / 2);

  const closeProgress = interpolate(frame, [closeFrame, closeFrame + transitionFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const openProgress = interpolate(frame, [openFrame, openFrame + transitionFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const barPx = maxBarPx * closeProgress * (1 - openProgress);

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {children}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: barPx, backgroundColor: barColor, pointerEvents: "none" }} />
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: barPx, backgroundColor: barColor, pointerEvents: "none" }} />
    </AbsoluteFill>
  );
};
