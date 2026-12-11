import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";

export interface NotificationItem {
  app: string;
  title: string;
  message: string;
  timeAgo?: string;
  accent?: string;
}

export interface OSNotificationStackProps {
  items: NotificationItem[];
  staggerFrames?: number;
  width?: number;
}

/** R187｜<OSNotificationStack> 仿 iOS / macOS 通知堆叠弹出组件 */
export const OSNotificationStack: React.FC<OSNotificationStackProps> = ({
  items,
  staggerFrames = 18,
  width = 440,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const visibleCount = items.filter((_, i) => frame >= i * staggerFrames).length;

  return (
    <div style={{ width, display: "flex", flexDirection: "column", gap: 14 }}>
      {items.slice(0, visibleCount).reverse().map((item, revIdx) => {
        const originalIdx = visibleCount - 1 - revIdx;
        const enter = spring({
          frame: Math.max(0, frame - originalIdx * staggerFrames),
          fps,
          config: SPRING_PRESETS.snappy,
        });
        return (
          <div
            key={`${item.title}-${originalIdx}`}
            style={{
              background: "rgba(255, 255, 255, 0.86)",
              backdropFilter: "blur(20px)",
              borderRadius: 20,
              padding: "16px 20px",
              border: "1px solid rgba(255,255,255,0.65)",
              boxShadow: "0 14px 36px rgba(15, 23, 42, 0.16)",
              transform: `translateY(${(1 - enter) * -28}px) scale(${0.92 + enter * 0.08})`,
              opacity: enter,
              fontFamily: FONT_STACKS.sans,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 4 }}>
              <span style={{ fontSize: 13, fontWeight: 700, color: item.accent ?? "#2563EB", textTransform: "uppercase" }}>
                {item.app}
              </span>
              <span style={{ fontSize: 12, color: "#64748B" }}>{item.timeAgo ?? "刚刚"}</span>
            </div>
            <div style={{ fontSize: 17, fontWeight: 700, color: "#0F172A" }}>{item.title}</div>
            <div style={{ fontSize: 15, color: "#334155", marginTop: 2 }}>{item.message}</div>
          </div>
        );
      })}
    </div>
  );
};
