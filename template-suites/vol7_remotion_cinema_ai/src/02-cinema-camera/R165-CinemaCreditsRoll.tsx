import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface CreditEntry {
  role: string;
  name: string;
}

export interface CinemaCreditsRollProps {
  title?: string;
  entries: CreditEntry[];
  backgroundColor?: string;
  textColor?: string;
  roleColor?: string;
}

/** R165｜电影级片尾滚动演职员表（<CinemaCreditsRoll>） */
export const CinemaCreditsRoll: React.FC<CinemaCreditsRollProps> = ({
  title = "CREDITS",
  entries,
  backgroundColor = "#05070D",
  textColor = "#F8FAFC",
  roleColor = "#94A3B8",
}) => {
  const frame = useCurrentFrame();
  const { height, durationInFrames } = useVideoConfig();
  const totalContentHeight = 140 + entries.length * 64;
  const translateY = interpolate(
    frame,
    [0, Math.max(1, durationInFrames)],
    [height * 0.85, -totalContentHeight],
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor,
        overflow: "hidden",
        WebkitMaskImage: "linear-gradient(to bottom, transparent 0%, black 14%, black 86%, transparent 100%)",
        maskImage: "linear-gradient(to bottom, transparent 0%, black 14%, black 86%, transparent 100%)",
      }}
    >
      <div
        style={{
          width: "100%",
          transform: `translate3d(0, ${translateY.toFixed(2)}px, 0)`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 24,
        }}
      >
        <div
          style={{
            fontFamily: FONT_STACKS.sans,
            fontSize: 34,
            letterSpacing: "0.26em",
            color: roleColor,
            marginBottom: 24,
            fontWeight: 600,
          }}
        >
          {title}
        </div>
        {entries.map((entry, idx) => (
          <div
            key={`${entry.role}-${idx}`}
            style={{
              display: "grid",
              gridTemplateColumns: "360px 360px",
              gap: 36,
              alignItems: "baseline",
            }}
          >
            <span style={{ textAlign: "right", fontFamily: FONT_STACKS.sans, fontSize: 22, color: roleColor }}>
              {entry.role}
            </span>
            <span style={{ textAlign: "left", fontFamily: FONT_STACKS.sans, fontSize: 26, color: textColor, fontWeight: 600 }}>
              {entry.name}
            </span>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
