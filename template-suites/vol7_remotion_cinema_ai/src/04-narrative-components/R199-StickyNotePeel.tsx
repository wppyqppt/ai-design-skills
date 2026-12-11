import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface StickyNotePeelProps {
  text: string;
  mode?: "stick" | "peel";
  triggerFrame?: number;
  noteColor?: string;
}

/** R199｜<StickyNotePeel> 便签纸贴上与撕下动画组件 */
export const StickyNotePeel: React.FC<StickyNotePeelProps> = ({
  text,
  mode = "stick",
  triggerFrame = 10,
  noteColor = "#FEF08A",
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [triggerFrame, triggerFrame + 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  const translateY = mode === "stick" ? (1 - p) * -40 : -p * 180;
  const rotateX = mode === "stick" ? (1 - p) * 28 : p * 65;
  const opacity = mode === "stick" ? p : 1 - p;

  return (
    <div style={{ perspective: 900 }}>
      <div
        style={{
          width: 300,
          minHeight: 240,
          background: noteColor,
          color: "#1C1917",
          padding: 28,
          borderRadius: "4px 4px 24px 4px",
          boxShadow: "0 18px 34px rgba(0,0,0,0.22)",
          transformOrigin: "top center",
          transform: `translateY(${translateY}px) rotateX(${rotateX}deg) rotate(-2deg)`,
          opacity,
          fontFamily: FONT_STACKS.sans,
          fontSize: 24,
          fontWeight: 600,
          lineHeight: 1.45,
        }}
      >
        {text}
      </div>
    </div>
  );
};
