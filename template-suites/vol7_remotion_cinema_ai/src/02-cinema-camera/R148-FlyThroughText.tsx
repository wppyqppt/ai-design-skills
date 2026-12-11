import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface FlyThroughTextProps {
  text: string;
  nextScene: React.ReactNode;
  startFrame?: number;
  durationInFrames?: number;
  backgroundColor?: string;
  textColor?: string;
  originX?: string;
  originY?: string;
}

/** R148｜Z 轴穿透大字转场（<FlyThroughText>） */
export const FlyThroughText: React.FC<FlyThroughTextProps> = ({
  text,
  nextScene,
  startFrame = 15,
  durationInFrames = 36,
  backgroundColor = "#05070D",
  textColor = "#F8FAFC",
  originX = "50%",
  originY = "50%",
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [startFrame, startFrame + durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.exp),
  });

  const scale = 1 + Math.pow(p, 2.4) * 27;
  const maskOpacity = interpolate(p, [0.72, 1], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const revealOpacity = interpolate(p, [0.25, 0.78], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor }}>
      <AbsoluteFill style={{ opacity: revealOpacity }}>{nextScene}</AbsoluteFill>
      {maskOpacity > 0.01 ? (
        <AbsoluteFill
          style={{
            backgroundColor,
            justifyContent: "center",
            alignItems: "center",
            opacity: maskOpacity,
            mixBlendMode: "normal",
          }}
        >
          <div
            style={{
              fontFamily: FONT_STACKS.sans,
              fontSize: 220,
              fontWeight: 900,
              letterSpacing: "-0.05em",
              color: textColor,
              transformOrigin: `${originX} ${originY}`,
              transform: `scale(${scale})`,
              lineHeight: 0.9,
              userSelect: "none",
            }}
          >
            {text}
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
