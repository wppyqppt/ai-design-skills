import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface LoupeInspectorProps {
  children: React.ReactNode;
  diameter?: number;
  zoom?: number;
  startPos?: [number, number];
  endPos?: [number, number];
}

/** R200｜<LoupeInspector> 光学放大镜巡检文档 / 网页组件 */
export const LoupeInspector: React.FC<LoupeInspectorProps> = ({
  children,
  diameter = 260,
  zoom = 2.0,
  startPos = [320, 320],
  endPos = [1280, 560],
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1]);
  const cx = startPos[0] + (endPos[0] - startPos[0]) * t;
  const cy = startPos[1] + (endPos[1] - startPos[1]) * t + Math.sin(t * Math.PI * 2) * 45;
  const r = diameter / 2;

  return (
    <AbsoluteFill>
      {children}
      <div
        style={{
          position: "absolute",
          left: cx - r,
          top: cy - r,
          width: diameter,
          height: diameter,
          borderRadius: "50%",
          overflow: "hidden",
          border: "4px solid rgba(255,255,255,0.85)",
          boxShadow: "0 20px 55px rgba(0,0,0,0.45)",
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            position: "absolute",
            left: r - cx * zoom,
            top: r - cy * zoom,
            transform: `scale(${zoom})`,
            transformOrigin: "top left",
          }}
        >
          {children}
        </div>
      </div>
    </AbsoluteFill>
  );
};
