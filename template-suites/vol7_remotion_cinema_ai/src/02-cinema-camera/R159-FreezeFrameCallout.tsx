import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";

export interface FreezeFrameCalloutProps {
  children: React.ReactNode;
  freezeAtFrame: number;
  holdFrames?: number;
  anchorX: number;
  anchorY: number;
  title: string;
  specText: string;
  accentColor?: string;
}

/** R159｜静帧定格 + 工程标注弹出（<FreezeFrameCallout>） */
export const FreezeFrameCallout: React.FC<FreezeFrameCalloutProps> = ({
  children,
  freezeAtFrame,
  holdFrames = 60,
  anchorX,
  anchorY,
  title,
  specText,
  accentColor = "#22D3EE",
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isFrozen = frame >= freezeAtFrame && frame < freezeAtFrame + holdFrames;
  const local = Math.max(0, frame - freezeAtFrame);
  const pop = isFrozen ? spring({ frame: local, fps, config: SPRING_PRESETS.snappy }) : 0;
  const lineLength = interpolate(pop, [0, 1], [0, 140]);

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ filter: isFrozen ? "saturate(0.75) contrast(1.06)" : undefined }}>
        {children}
      </AbsoluteFill>
      {isFrozen ? (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
            <circle cx={anchorX} cy={anchorY} r={8 * pop} fill={accentColor} />
            <circle cx={anchorX} cy={anchorY} r={18 * pop} fill="none" stroke={accentColor} strokeWidth={2} opacity={0.6} />
            <polyline
              points={`${anchorX},${anchorY} ${anchorX + lineLength * 0.7},${anchorY - lineLength * 0.7} ${anchorX + lineLength * 1.5},${anchorY - lineLength * 0.7}`}
              fill="none"
              stroke={accentColor}
              strokeWidth={2.5}
            />
          </svg>
          <div
            style={{
              position: "absolute",
              left: anchorX + 195,
              top: anchorY - 128,
              background: "rgba(9, 13, 24, 0.88)",
              border: `1px solid ${accentColor}`,
              borderRadius: 12,
              padding: "14px 20px",
              opacity: pop,
              transform: `translateY(${(1 - pop) * 14}px)`,
              maxWidth: 340,
            }}
          >
            <div style={{ fontFamily: FONT_STACKS.mono, fontSize: 16, color: accentColor, fontWeight: 700 }}>{title}</div>
            <div style={{ fontFamily: FONT_STACKS.sans, fontSize: 20, color: "#F8FAFC", marginTop: 6 }}>{specText}</div>
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
