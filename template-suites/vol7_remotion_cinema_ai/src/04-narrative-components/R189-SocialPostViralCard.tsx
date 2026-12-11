import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";

export interface SocialPostViralCardProps {
  author: string;
  handle: string;
  content: string;
  startLikes?: number;
  endLikes?: number;
  reposts?: number;
  bookmarks?: number;
}

/** R189｜<SocialPostViralCard> 社媒帖子与点赞暴涨动画卡 */
export const SocialPostViralCard: React.FC<SocialPostViralCardProps> = ({
  author,
  handle,
  content,
  startLikes = 12,
  endLikes = 12800,
  reposts = 2450,
  bookmarks = 4120,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ramp = interpolate(frame, [10, 75], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.exp),
  });
  const likes = Math.round(startLikes + (endLikes - startLikes) * ramp);
  const heartPop = spring({ frame: Math.max(0, frame - 14), fps, config: SPRING_PRESETS.bouncy });

  const fmt = (n: number) => (n >= 1000 ? `${(n / 1000).toFixed(1)}K` : String(n));

  return (
    <div
      style={{
        width: 640,
        background: "#FFFFFF",
        color: "#0F172A",
        borderRadius: 24,
        padding: 32,
        boxShadow: "0 24px 64px rgba(15,23,42,0.18)",
        fontFamily: FONT_STACKS.sans,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
        <div style={{ width: 52, height: 52, borderRadius: "50%", background: "#0F172A", color: "#FFF", display: "grid", placeItems: "center", fontWeight: 800, fontSize: 20 }}>
          {author.slice(0, 1).toUpperCase()}
        </div>
        <div>
          <div style={{ fontSize: 20, fontWeight: 700 }}>{author}</div>
          <div style={{ fontSize: 15, color: "#64748B" }}>{handle}</div>
        </div>
      </div>
      <p style={{ fontSize: 24, lineHeight: 1.5, marginTop: 22, marginBottom: 26 }}>{content}</p>
      <div style={{ display: "flex", gap: 36, borderTop: "1px solid #E2E8F0", paddingTop: 18, fontSize: 18, fontWeight: 700, color: "#475569" }}>
        <span style={{ color: "#E11D48", transform: `scale(${0.9 + heartPop * 0.16})`, display: "inline-block" }}>
          ♥ {fmt(likes)}
        </span>
        <span>↻ {fmt(Math.round(reposts * ramp))}</span>
        <span>★ {fmt(Math.round(bookmarks * ramp))}</span>
      </div>
    </div>
  );
};
