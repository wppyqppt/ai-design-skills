import React, { useId } from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface WhipPanTransitionProps {
  sceneA: React.ReactNode;
  sceneB: React.ReactNode;
  transitionFrame?: number;
  durationInFrames?: number;
  direction?: "left" | "right" | "up" | "down";
  maxBlur?: number;
}

/** R147｜一镜到底高速甩镜转场（<WhipPanTransition>） */
export const WhipPanTransition: React.FC<WhipPanTransitionProps> = ({
  sceneA,
  sceneB,
  transitionFrame = 45,
  durationInFrames = 10,
  direction = "left",
  maxBlur = 24,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const filterId = `whip-blur-${useId().replace(/:/g, "")}`;

  const rawProgress = interpolate(
    frame,
    [transitionFrame, transitionFrame + durationInFrames],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  const settled = spring({
    frame: Math.max(0, frame - (transitionFrame + Math.floor(durationInFrames * 0.45))),
    fps,
    config: { damping: 16, stiffness: 260, mass: 0.6 },
  });

  const blurAmount = Math.sin(rawProgress * Math.PI) * maxBlur;
  const horizontal = direction === "left" || direction === "right";
  const sign = direction === "left" || direction === "up" ? -1 : 1;
  const axisSize = horizontal ? width : height;

  const offsetA = sign * rawProgress * axisSize;
  const offsetB = -sign * (1 - (rawProgress < 0.5 ? rawProgress * 0.5 : settled)) * axisSize;
  const stdDev = horizontal ? `${blurAmount.toFixed(1)},0` : `0,${blurAmount.toFixed(1)}`;

  const translate = (val: number) => (horizontal ? `translateX(${val}px)` : `translateY(${val}px)`);

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <defs>
          <filter id={filterId}>
            <feGaussianBlur in="SourceGraphic" stdDeviation={stdDev} />
          </filter>
        </defs>
      </svg>
      <AbsoluteFill
        style={{
          filter: blurAmount > 0.4 ? `url(#${filterId})` : undefined,
        }}
      >
        {rawProgress < 1 ? (
          <AbsoluteFill style={{ transform: translate(offsetA) }}>{sceneA}</AbsoluteFill>
        ) : null}
        {frame >= transitionFrame ? (
          <AbsoluteFill style={{ transform: translate(offsetB) }}>{sceneB}</AbsoluteFill>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
