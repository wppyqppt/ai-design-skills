import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export interface SplitDiopterFrameProps {
  leftMacro: React.ReactNode;
  rightWide: React.ReactNode;
  slantPercent?: number;
  dividerColor?: string;
  animateSplit?: boolean;
}

/** R152｜双焦分屏构图（<SplitDiopterFrame>） */
export const SplitDiopterFrame: React.FC<SplitDiopterFrameProps> = ({
  leftMacro,
  rightWide,
  slantPercent = 6,
  dividerColor = "rgba(255,255,255,0.45)",
  animateSplit = true,
}) => {
  const frame = useCurrentFrame();
  const splitCenter = animateSplit
    ? interpolate(frame, [0, 30], [56, 48], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : 50;

  const topX = splitCenter + slantPercent / 2;
  const botX = splitCenter - slantPercent / 2;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ clipPath: `polygon(0% 0%, ${topX}% 0%, ${botX}% 100%, 0% 100%)` }}>
        {leftMacro}
      </AbsoluteFill>
      <AbsoluteFill style={{ clipPath: `polygon(${topX}% 0%, 100% 0%, 100% 100%, ${botX}% 100%)` }}>
        {rightWide}
      </AbsoluteFill>
      <svg
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none" }}
      >
        <line x1={topX} y1={0} x2={botX} y2={100} stroke={dividerColor} strokeWidth={0.25} />
      </svg>
    </AbsoluteFill>
  );
};
