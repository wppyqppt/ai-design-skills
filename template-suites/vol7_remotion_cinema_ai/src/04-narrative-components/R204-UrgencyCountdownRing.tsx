import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface UrgencyCountdownRingProps {
  totalSeconds?: number;
  size?: number;
  normalColor?: string;
  urgentColor?: string;
}

/** R204｜<UrgencyCountdownRing> 环形倒计时紧迫感组件 */
export const UrgencyCountdownRing: React.FC<UrgencyCountdownRingProps> = ({
  totalSeconds = 10,
  size = 240,
  normalColor = "#22D3EE",
  urgentColor = "#EF4444",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const elapsed = frame / fps;
  const remaining = Math.max(0, totalSeconds - elapsed);
  const ratio = remaining / Math.max(0.01, totalSeconds);
  const urgent = remaining <= 3;
  const pulse = urgent ? 1 + Math.sin(frame * 0.5) * 0.05 : 1;

  const r = size * 0.42;
  const circ = 2 * Math.PI * r;
  const color = urgent ? urgentColor : normalColor;

  return (
    <div style={{ width: size, height: size, position: "relative", transform: `scale(${pulse})` }}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.14)" strokeWidth={12} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={12}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={circ * (1 - ratio)}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
        />
      </svg>
      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "grid",
          placeItems: "center",
          fontFamily: FONT_STACKS.mono,
          fontSize: size * 0.28,
          fontWeight: 800,
          color,
        }}
      >
        {Math.ceil(remaining)}
      </div>
    </div>
  );
};
