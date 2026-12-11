import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface DynamicGridOverlayProps {
  mode?: "swiss-12" | "golden-spiral";
  triggerFrame?: number;
  durationInFrames?: number;
  peakOpacity?: number;
  color?: string;
}

/** R151｜动态黄金分割与构图辅助网格（<DynamicGridOverlay>） */
export const DynamicGridOverlay: React.FC<DynamicGridOverlayProps> = ({
  mode = "swiss-12",
  triggerFrame = 0,
  durationInFrames = 24,
  peakOpacity = 0.18,
  color = "#FFFFFF",
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const mid = triggerFrame + durationInFrames / 2;
  const opacity = interpolate(
    frame,
    [triggerFrame, mid, triggerFrame + durationInFrames],
    [0, peakOpacity, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  if (opacity <= 0.002) return null;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity }}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
        {mode === "swiss-12" ? (
          <>
            {Array.from({ length: 13 }).map((_, idx) => {
              const x = (width / 12) * idx;
              return <line key={`v-${idx}`} x1={x} y1={0} x2={x} y2={height} stroke={color} strokeWidth={1} />;
            })}
            {Array.from({ length: 7 }).map((_, idx) => {
              const y = (height / 6) * idx;
              return <line key={`h-${idx}`} x1={0} y1={y} x2={width} y2={y} stroke={color} strokeWidth={1} />;
            })}
          </>
        ) : (
          <>
            <line x1={width * 0.618} y1={0} x2={width * 0.618} y2={height} stroke={color} strokeWidth={1} />
            <line x1={0} y1={height * 0.618} x2={width} y2={height * 0.618} stroke={color} strokeWidth={1} />
            <line x1={width * 0.382} y1={0} x2={width * 0.382} y2={height} stroke={color} strokeWidth={1} strokeDasharray="6 6" />
            <path
              d={`M 0 ${height} A ${height} ${height} 0 0 1 ${height} 0 A ${height * 0.618} ${height * 0.618} 0 0 1 ${width} ${height * 0.618}`}
              fill="none"
              stroke={color}
              strokeWidth={1.25}
            />
          </>
        )}
      </svg>
    </AbsoluteFill>
  );
};
