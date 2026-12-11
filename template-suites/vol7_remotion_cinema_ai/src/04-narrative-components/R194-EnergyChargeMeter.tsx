import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface EnergyChargeMeterProps {
  label?: string;
  segments?: number;
  targetPercent?: number;
  accentColor?: string;
}

/** R194｜<EnergyChargeMeter> 精密电量 / 算力 / 进度充能条 */
export const EnergyChargeMeter: React.FC<EnergyChargeMeterProps> = ({
  label = "COMPUTE CAPACITY",
  segments = 20,
  targetPercent = 100,
  accentColor = "#EA580C",
}) => {
  const frame = useCurrentFrame();
  const pct = interpolate(frame, [0, 50], [0, targetPercent], { extrapolateRight: "clamp" });
  const lit = Math.round((pct / 100) * segments);
  const fullGlow = pct >= targetPercent - 0.5;

  return (
    <div style={{ width: 620, fontFamily: FONT_STACKS.mono }}>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 12, fontSize: 16, color: "#94A3B8" }}>
        <span>{label}</span>
        <span style={{ color: "#F8FAFC", fontWeight: 700 }}>{Math.round(pct)}%</span>
      </div>
      <div style={{ display: "flex", gap: 6, padding: 10, borderRadius: 10, border: "1px solid rgba(255,255,255,0.16)", background: "#0F172A" }}>
        {Array.from({ length: segments }).map((_, i) => {
          const active = i < lit;
          return (
            <div
              key={i}
              style={{
                flex: 1,
                height: 36,
                borderRadius: 4,
                background: active ? accentColor : "rgba(148,163,184,0.18)",
                boxShadow: active && fullGlow ? `0 0 14px ${accentColor}` : undefined,
              }}
            />
          );
        })}
      </div>
    </div>
  );
};
