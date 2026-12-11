import React, { useId } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import type { ThemeMode } from "../shared/types";

export interface AdaptiveFilmFinishProps {
  theme: ThemeMode;
  grainOpacity?: number;
  vignetteStrength?: number;
}

/** R210｜自适应亮度颗粒与暗角控制（<AdaptiveFilmFinish>） */
export const AdaptiveFilmFinish: React.FC<AdaptiveFilmFinishProps> = ({
  theme,
  grainOpacity,
  vignetteStrength,
}) => {
  const frame = useCurrentFrame();
  const id = `grain-${useId().replace(/:/g, "")}`;
  const mixBlendMode = theme === "dark" ? "soft-light" : "multiply";
  const resolvedGrain = grainOpacity ?? (theme === "dark" ? 0.08 : 0.045);
  const resolvedVignette = vignetteStrength ?? (theme === "dark" ? 0.34 : 0.12);

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: resolvedGrain, mixBlendMode }}>
        <filter id={id}>
          <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves={2} seed={frame % 60} />
        </filter>
        <rect width="100%" height="100%" filter={`url(#${id})`} />
      </svg>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,${resolvedVignette}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
