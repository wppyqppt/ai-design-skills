import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface StampImpactFXProps {
  label?: string;
  triggerFrame?: number;
  color?: string;
  rotationDeg?: number;
}

/** R198｜<StampImpactFX> 实体印章 / 钢印盖章冲击特效 */
export const StampImpactFX: React.FC<StampImpactFXProps> = ({
  label = "VERIFIED",
  triggerFrame = 15,
  color = "#DC2626",
  rotationDeg = -11,
}) => {
  const frame = useCurrentFrame();
  if (frame < triggerFrame) return null;
  const p = interpolate(frame, [triggerFrame, triggerFrame + 7], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.exp),
  });
  const scale = interpolate(p, [0, 1], [2.5, 1.0]);
  const impact = frame === triggerFrame + 7 ? 4 : frame === triggerFrame + 8 ? -2 : 0;

  return (
    <div
      style={{
        display: "inline-block",
        padding: "14px 34px",
        border: `6px solid ${color}`,
        borderRadius: 10,
        color,
        fontFamily: FONT_STACKS.mono,
        fontSize: 44,
        fontWeight: 900,
        letterSpacing: "0.14em",
        transform: `translate(${impact}px, ${-impact}px) rotate(${rotationDeg}deg) scale(${scale})`,
        opacity: interpolate(p, [0, 0.2], [0, 0.92], { extrapolateRight: "clamp" }),
      }}
    >
      {label}
    </div>
  );
};
