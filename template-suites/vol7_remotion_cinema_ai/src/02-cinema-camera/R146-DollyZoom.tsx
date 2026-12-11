import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

export interface DollyZoomProps {
  background: React.ReactNode;
  foreground: React.ReactNode;
  startFrame?: number;
  durationInFrames?: number;
  bgStartScale?: number;
  bgEndScale?: number;
  perspectivePx?: number;
}

/** R146｜希区柯克滑动变焦（<DollyZoom>） */
export const DollyZoom: React.FC<DollyZoomProps> = ({
  background,
  foreground,
  startFrame = 0,
  durationInFrames = 45,
  bgStartScale = 1.0,
  bgEndScale = 1.45,
  perspectivePx = 1100,
}) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [startFrame, startFrame + durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const bgScale = interpolate(progress, [0, 1], [bgStartScale, bgEndScale]);
  const bgTilt = interpolate(progress, [0, 1], [0, 2.2]);
  const fgMicroScale = interpolate(progress, [0, 1], [1.0, 0.985]);

  return (
    <AbsoluteFill style={{ perspective: `${perspectivePx}px`, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `scale(${bgScale}) rotateX(${bgTilt}deg)`,
          transformOrigin: "center center",
        }}
      >
        {background}
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          transform: `scale(${fgMicroScale})`,
          transformOrigin: "center center",
          pointerEvents: "none",
        }}
      >
        {foreground}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
