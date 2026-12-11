import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface RoutePoint {
  x: number;
  y: number;
  label?: string;
}

export interface MapRouteTraceProps {
  points: RoutePoint[];
  totalKm: number;
  accentColor?: string;
  width?: number;
  height?: number;
}

/** R193｜<MapRouteTrace> 地图路径轨迹动态描边组件 */
export const MapRouteTrace: React.FC<MapRouteTraceProps> = ({
  points,
  totalKm,
  accentColor = "#22D3EE",
  width = 920,
  height = 520,
}) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, 75], [0, 1], { extrapolateRight: "clamp" });
  const poly = points.map((p) => `${p.x},${p.y}`).join(" ");
  const approxLen = 1800;
  const idx = Math.min(points.length - 1, Math.floor(progress * (points.length - 1)));
  const head = points[idx] ?? { x: 0, y: 0 };

  return (
    <div style={{ position: "relative", width, height, background: "#0B1324", borderRadius: 20, overflow: "hidden" }}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
        <polyline
          points={poly}
          fill="none"
          stroke={accentColor}
          strokeWidth={4}
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray={approxLen}
          strokeDashoffset={approxLen * (1 - progress)}
        />
        <circle cx={head.x} cy={head.y} r={10} fill={accentColor} />
        <circle cx={head.x} cy={head.y} r={22} fill={accentColor} opacity={0.28} />
        {points.map((pt, i) =>
          pt.label ? (
            <text key={i} x={pt.x + 14} y={pt.y - 12} fill="#E2E8F0" fontSize={16} fontFamily={FONT_STACKS.sans}>
              {pt.label}
            </text>
          ) : null,
        )}
      </svg>
      <div
        style={{
          position: "absolute",
          right: 28,
          bottom: 24,
          fontFamily: FONT_STACKS.mono,
          fontSize: 28,
          fontWeight: 700,
          color: "#F8FAFC",
        }}
      >
        {Math.round(totalKm * progress).toLocaleString("en-US")} km
      </div>
    </div>
  );
};
