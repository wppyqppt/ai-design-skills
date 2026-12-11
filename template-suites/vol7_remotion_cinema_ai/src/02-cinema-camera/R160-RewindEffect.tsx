import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface RewindEffectProps {
  children: React.ReactNode;
  active?: boolean;
  speedLabel?: string;
}

/** R160｜时间倒流磁带回溯效果（<RewindEffect>） */
export const RewindEffect: React.FC<RewindEffectProps> = ({
  children,
  active = true,
  speedLabel = "<< REW 4X",
}) => {
  const frame = useCurrentFrame();
  const jitter = active ? ((frame % 3) - 1) * 1.5 : 0;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `translateX(${jitter}px)`,
          filter: active ? "contrast(1.12) saturate(0.82)" : undefined,
        }}
      >
        {children}
      </AbsoluteFill>
      {active ? (
        <>
          <AbsoluteFill
            style={{
              backgroundImage: "repeating-linear-gradient(0deg, rgba(255,255,255,0.06) 0px, rgba(255,255,255,0.06) 1px, transparent 1px, transparent 4px)",
              pointerEvents: "none",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: 42,
              left: 48,
              padding: "8px 16px",
              borderRadius: 6,
              backgroundColor: "rgba(0,0,0,0.68)",
              border: "1px solid rgba(255,255,255,0.28)",
              fontFamily: FONT_STACKS.mono,
              fontSize: 22,
              color: "#F8FAFC",
              letterSpacing: "0.08em",
            }}
          >
            {speedLabel}
          </div>
        </>
      ) : null}
    </AbsoluteFill>
  );
};
