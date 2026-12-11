import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";
import { decodeText } from "../shared/motion";

export interface TargetLockHUDProps {
  x: number;
  y: number;
  boxSize?: number;
  telemetry: string;
  accentColor?: string;
}

/** R201｜<TargetLockHUD> 雷达扫描与目标锁定框组件 */
export const TargetLockHUD: React.FC<TargetLockHUDProps> = ({
  x,
  y,
  boxSize = 180,
  telemetry,
  accentColor = "#22D3EE",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const lock = spring({ frame, fps, config: SPRING_PRESETS.snappy });
  const spread = (1 - lock) * 90;
  const half = boxSize / 2 + spread;
  const corner = 24;

  return (
    <div style={{ position: "absolute", left: x, top: y, pointerEvents: "none" }}>
      <svg width={boxSize + 240} height={boxSize + 240} style={{ position: "absolute", left: -(boxSize / 2 + 120), top: -(boxSize / 2 + 120) }}>
        {[
          [-1, -1],
          [1, -1],
          [-1, 1],
          [1, 1],
        ].map(([sx, sy], i) => {
          const cx = boxSize / 2 + 120 + sx * half;
          const cy = boxSize / 2 + 120 + sy * half;
          return (
            <path
              key={i}
              d={`M ${cx - sx * corner} ${cy} L ${cx} ${cy} L ${cx} ${cy - sy * corner}`}
              fill="none"
              stroke={accentColor}
              strokeWidth={3}
            />
          );
        })}
      </svg>
      <div
        style={{
          position: "absolute",
          left: boxSize / 2 + 22,
          top: -18,
          fontFamily: FONT_STACKS.mono,
          fontSize: 16,
          color: accentColor,
          background: "rgba(5,7,13,0.78)",
          padding: "6px 12px",
          borderLeft: `3px solid ${accentColor}`,
          whiteSpace: "nowrap",
        }}
      >
        {decodeText(telemetry, lock)}
      </div>
    </div>
  );
};
