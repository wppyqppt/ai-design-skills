import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface DominoChainReactionProps {
  milestones: string[];
  staggerFrames?: number;
  accentColor?: string;
}

/** R196｜<DominoChainReaction> 多米诺骨牌连锁反应隐喻动画 */
export const DominoChainReaction: React.FC<DominoChainReactionProps> = ({
  milestones,
  staggerFrames = 10,
  accentColor = "#38BDF8",
}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ display: "flex", alignItems: "flex-end", gap: 38, height: 260, padding: "0 40px" }}>
      {milestones.map((label, idx) => {
        const start = idx * staggerFrames;
        const angle = interpolate(frame, [start, start + 14], [0, 58], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        const lit = frame >= start + 4;
        return (
          <div key={label} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
            <div
              style={{
                width: 34,
                height: 150,
                borderRadius: 8,
                background: lit ? accentColor : "rgba(148,163,184,0.28)",
                border: "1px solid rgba(255,255,255,0.24)",
                transformOrigin: "bottom right",
                transform: `rotate(${angle}deg)`,
                boxShadow: lit ? `0 0 24px ${accentColor}66` : undefined,
              }}
            />
            <span style={{ fontFamily: FONT_STACKS.sans, fontSize: 16, fontWeight: 600, color: lit ? "#F8FAFC" : "#64748B" }}>
              {label}
            </span>
          </div>
        );
      })}
    </div>
  );
};
