import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";

export interface ChatMessage {
  sender: string;
  initials: string;
  text: string;
  time: string;
  self?: boolean;
  codeSnippet?: string;
  reaction?: string;
}

export interface ChatThreadFlowProps {
  messages: ChatMessage[];
  staggerFrames?: number;
  accentColor?: string;
}

/** R188｜<ChatThreadFlow> 仿微信 / Slack / Discord 群聊对话流组件 */
export const ChatThreadFlow: React.FC<ChatThreadFlowProps> = ({
  messages,
  staggerFrames = 24,
  accentColor = "#2563EB",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18, width: 720, fontFamily: FONT_STACKS.sans }}>
      {messages.map((msg, idx) => {
        const start = idx * staggerFrames;
        if (frame < start) return null;
        const pop = spring({ frame: frame - start, fps, config: SPRING_PRESETS.snappy });
        const reactPop = msg.reaction
          ? spring({ frame: Math.max(0, frame - start - 12), fps, config: SPRING_PRESETS.bouncy })
          : 0;
        return (
          <div
            key={`${msg.sender}-${idx}`}
            style={{
              display: "flex",
              flexDirection: msg.self ? "row-reverse" : "row",
              gap: 14,
              alignItems: "flex-start",
              opacity: pop,
              transform: `translateY(${(1 - pop) * 20}px)`,
            }}
          >
            <div
              style={{
                width: 44,
                height: 44,
                borderRadius: 12,
                background: msg.self ? accentColor : "#1E293B",
                color: "#FFFFFF",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontWeight: 700,
                fontSize: 16,
                flexShrink: 0,
              }}
            >
              {msg.initials}
            </div>
            <div style={{ maxWidth: 540 }}>
              <div style={{ fontSize: 14, color: "#94A3B8", marginBottom: 4, textAlign: msg.self ? "right" : "left" }}>
                {msg.sender} · {msg.time}
              </div>
              <div
                style={{
                  background: msg.self ? accentColor : "#1E293B",
                  color: "#F8FAFC",
                  padding: "14px 18px",
                  borderRadius: 16,
                  fontSize: 18,
                  lineHeight: 1.5,
                }}
              >
                {msg.text}
                {msg.codeSnippet ? (
                  <pre
                    style={{
                      marginTop: 10,
                      padding: 12,
                      borderRadius: 10,
                      background: "rgba(0,0,0,0.35)",
                      fontFamily: FONT_STACKS.mono,
                      fontSize: 14,
                      overflow: "hidden",
                    }}
                  >
                    {msg.codeSnippet}
                  </pre>
                ) : null}
              </div>
              {msg.reaction && reactPop > 0.05 ? (
                <div
                  style={{
                    display: "inline-block",
                    marginTop: 6,
                    padding: "4px 10px",
                    borderRadius: 999,
                    background: "rgba(255,255,255,0.12)",
                    fontSize: 16,
                    transform: `scale(${reactPop})`,
                  }}
                >
                  {msg.reaction}
                </div>
              ) : null}
            </div>
          </div>
        );
      })}
    </div>
  );
};
