import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";

export interface CalendarPageFlipProps {
  month: string;
  startDay: number;
  targetDay: number;
  eventLabel?: string;
  accentColor?: string;
}

/** R192｜<CalendarPageFlip> 复古日历高速翻页组件 */
export const CalendarPageFlip: React.FC<CalendarPageFlipProps> = ({
  month,
  startDay,
  targetDay,
  eventLabel = "LAUNCH DAY",
  accentColor = "#DC2626",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = interpolate(frame, [0, 48], [0, 1], { extrapolateRight: "clamp" });
  const currentDay = Math.round(startDay + (targetDay - startDay) * progress);
  const landed = frame >= 48;
  const circleDraw = landed ? spring({ frame: frame - 48, fps, config: SPRING_PRESETS.snappy }) : 0;

  return (
    <div
      style={{
        width: 340,
        borderRadius: 24,
        overflow: "hidden",
        background: "#FAF8F5",
        boxShadow: "0 24px 60px rgba(0,0,0,0.32)",
        fontFamily: FONT_STACKS.sans,
        textAlign: "center",
      }}
    >
      <div style={{ background: accentColor, color: "#FFFFFF", padding: "18px 0", fontSize: 24, fontWeight: 800, letterSpacing: "0.14em" }}>
        {month}
      </div>
      <div style={{ position: "relative", padding: "36px 24px 42px" }}>
        <div style={{ fontSize: 132, fontWeight: 900, color: "#1C1917", lineHeight: 1 }}>{currentDay}</div>
        {landed ? (
          <svg width={220} height={150} viewBox="0 0 220 150" style={{ position: "absolute", top: 24, left: 60 }}>
            <ellipse
              cx={110}
              cy={75}
              rx={88}
              ry={62}
              fill="none"
              stroke={accentColor}
              strokeWidth={6}
              strokeDasharray={480}
              strokeDashoffset={480 * (1 - circleDraw)}
            />
          </svg>
        ) : null}
        <div style={{ marginTop: 18, fontSize: 16, fontWeight: 700, color: accentColor, opacity: circleDraw }}>
          {eventLabel}
        </div>
      </div>
    </div>
  );
};
