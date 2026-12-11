import React from "react";
import { getRemotionEnvironment, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS } from "../shared/tokens";
import { beatPulse } from "../shared/motion";

export interface DebugTimelineHUDProps {
  sceneName: string;
  bpm?: number;
  forceShow?: boolean;
}

/** R214｜Studio 调试时间线叠加层（<DebugTimelineHUD>） */
export const DebugTimelineHUD: React.FC<DebugTimelineHUDProps> = ({
  sceneName,
  bpm = 120,
  forceShow = false,
}) => {
  const env = getRemotionEnvironment();
  if (!forceShow && env.isRendering) return null;

  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const sec = (frame / fps).toFixed(2);
  const pulse = beatPulse(frame, bpm, fps);

  return (
    <div
      style={{
        position: "absolute",
        top: 16,
        left: 16,
        right: 16,
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        padding: "10px 18px",
        borderRadius: 10,
        background: "rgba(5, 7, 13, 0.78)",
        border: "1px solid rgba(34, 211, 238, 0.4)",
        fontFamily: FONT_STACKS.mono,
        fontSize: 14,
        color: "#E2E8F0",
        pointerEvents: "none",
        zIndex: 9999,
      }}
    >
      <span>SCENE: {sceneName}</span>
      <span>FRAME: {frame}/{durationInFrames} ({sec}s @ {fps}fps)</span>
      <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
        <span
          style={{
            width: 10,
            height: 10,
            borderRadius: "50%",
            background: "#22D3EE",
            opacity: 0.25 + pulse * 0.75,
          }}
        />
        {bpm} BPM
      </span>
    </div>
  );
};
