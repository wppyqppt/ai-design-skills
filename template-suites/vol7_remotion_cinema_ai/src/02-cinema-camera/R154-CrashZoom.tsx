import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

export interface CrashZoomProps {
  children: React.ReactNode;
  triggerFrame?: number;
  durationInFrames?: number;
  targetScale?: number;
  focalOrigin?: string;
}

/** R154｜极速缩放冲击（<CrashZoom>） */
export const CrashZoom: React.FC<CrashZoomProps> = ({
  children,
  triggerFrame = 18,
  durationInFrames = 6,
  targetScale = 2.2,
  focalOrigin = "50% 50%",
}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(
    frame,
    [triggerFrame, triggerFrame + durationInFrames],
    [1, targetScale],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.exp),
    },
  );

  const impactFrame = triggerFrame + durationInFrames;
  const shakeX = frame === impactFrame ? 7 : frame === impactFrame + 1 ? -4 : 0;
  const shakeY = frame === impactFrame ? -5 : frame === impactFrame + 1 ? 3 : 0;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transformOrigin: focalOrigin,
          transform: `translate(${shakeX}px, ${shakeY}px) scale(${scale})`,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
