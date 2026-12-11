import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface MacroGlideProps {
  children: React.ReactNode;
  angleDeg?: number;
  distancePx?: number;
  scale?: number;
}

/** R162｜微距平移扫掠（<MacroGlide>） */
export const MacroGlide: React.FC<MacroGlideProps> = ({
  children,
  angleDeg = 12,
  distancePx = 120,
  scale = 1.18,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = interpolate(frame, [0, Math.max(1, durationInFrames)], [-0.5, 0.5]);
  const rad = (angleDeg * Math.PI) / 180;
  const tx = Math.cos(rad) * distancePx * p;
  const ty = Math.sin(rad) * distancePx * p;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `scale(${scale}) translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0)`,
        }}
      >
        {children}
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background: "radial-gradient(circle at 50% 50%, transparent 55%, rgba(0,0,0,0.34) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
