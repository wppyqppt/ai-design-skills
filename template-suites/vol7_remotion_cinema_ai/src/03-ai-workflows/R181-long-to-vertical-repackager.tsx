import React from "react";
import { AbsoluteFill, OffthreadVideo, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS } from "../shared/tokens";
import type { WordTimestamp } from "../shared/types";

export interface LongToVerticalRepackagerProps {
  videoSrc: string;
  topTitleLine1: string;
  topTitleLine2: string;
  words: WordTimestamp[];
  accentColor?: string;
}

/** R181｜长视频高光自动二次包装器（横转竖 + 字幕 + 标题栏） */
export const LongToVerticalRepackager: React.FC<LongToVerticalRepackagerProps> = ({
  videoSrc,
  topTitleLine1,
  topTitleLine2,
  words,
  accentColor = "#FACC15",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
  const activeIdx = words.findIndex((w) => now >= w.startSec && now <= w.endSec);
  const windowWords = words.slice(Math.max(0, activeIdx - 3), Math.max(6, activeIdx + 4));

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070D", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter: "blur(36px) brightness(0.42)", transform: "scale(1.6)" }}>
        <OffthreadVideo src={videoSrc} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 140, left: 64, right: 64, textAlign: "center", fontFamily: FONT_STACKS.sans }}>
        <div style={{ fontSize: 52, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.2 }}>{topTitleLine1}</div>
        <div style={{ fontSize: 44, fontWeight: 800, color: accentColor, marginTop: 10 }}>{topTitleLine2}</div>
      </div>
      <div style={{ position: "absolute", top: "36%", left: 32, right: 32, borderRadius: 20, overflow: "hidden", boxShadow: "0 24px 60px rgba(0,0,0,0.55)" }}>
        <OffthreadVideo src={videoSrc} style={{ width: "100%", aspectRatio: "16 / 9" }} />
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 240,
          left: 64,
          right: 64,
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: 12,
          fontFamily: FONT_STACKS.sans,
          fontSize: 42,
          fontWeight: 800,
        }}
      >
        {windowWords.map((w, i) => {
          const isNow = now >= w.startSec && now <= w.endSec;
          return (
            <span key={`${w.word}-${i}`} style={{ color: isNow ? accentColor : "#FFFFFF", transform: isNow ? "scale(1.08)" : "scale(1)" }}>
              {w.word}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
