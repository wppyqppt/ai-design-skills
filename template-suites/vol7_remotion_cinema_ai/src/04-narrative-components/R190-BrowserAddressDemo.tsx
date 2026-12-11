import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface BrowserAddressDemoProps {
  url: string;
  accentColor?: string;
  children: React.ReactNode;
}

/** R190｜<BrowserAddressDemo> 拟真浏览器地址栏输入与加载条 */
export const BrowserAddressDemo: React.FC<BrowserAddressDemoProps> = ({
  url,
  accentColor = "#2563EB",
  children,
}) => {
  const frame = useCurrentFrame();
  const typedChars = Math.floor(interpolate(frame, [0, 30], [0, url.length], { extrapolateRight: "clamp" }));
  const loadProgress = interpolate(frame, [32, 54], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const contentOpacity = interpolate(frame, [50, 62], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <div
      style={{
        width: 1120,
        height: 680,
        borderRadius: 18,
        overflow: "hidden",
        border: "1px solid rgba(148,163,184,0.28)",
        background: "#0F172A",
        display: "flex",
        flexDirection: "column",
        boxShadow: "0 30px 80px rgba(0,0,0,0.45)",
      }}
    >
      <div style={{ height: 54, background: "#1E293B", display: "flex", alignItems: "center", padding: "0 20px", gap: 16 }}>
        <div style={{ display: "flex", gap: 8 }}>
          <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#EF4444" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#F59E0B" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#10B981" }} />
        </div>
        <div
          style={{
            flex: 1,
            height: 34,
            borderRadius: 8,
            background: "#0F172A",
            display: "flex",
            alignItems: "center",
            padding: "0 14px",
            fontFamily: FONT_STACKS.mono,
            fontSize: 15,
            color: "#E2E8F0",
          }}
        >
          {url.slice(0, typedChars)}
          {frame < 32 && frame % 12 < 6 ? <span style={{ color: accentColor }}>|</span> : null}
        </div>
      </div>
      <div style={{ height: 3, background: "transparent", width: "100%" }}>
        <div style={{ height: "100%", width: `${loadProgress}%`, background: accentColor, opacity: loadProgress < 100 ? 1 : 0 }} />
      </div>
      <div style={{ flex: 1, position: "relative" }}>
        {contentOpacity < 1 ? (
          <AbsoluteFill style={{ padding: 36, gap: 20, opacity: 1 - contentOpacity }}>
            <div style={{ height: 42, width: "42%", borderRadius: 10, background: "rgba(148,163,184,0.16)" }} />
            <div style={{ height: 180, width: "100%", borderRadius: 14, background: "rgba(148,163,184,0.12)" }} />
            <div style={{ height: 180, width: "86%", borderRadius: 14, background: "rgba(148,163,184,0.10)" }} />
          </AbsoluteFill>
        ) : null}
        <AbsoluteFill style={{ opacity: contentOpacity }}>{children}</AbsoluteFill>
      </div>
    </div>
  );
};
