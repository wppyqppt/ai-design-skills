import React, { useId } from "react";
import { AbsoluteFill } from "remotion";

export type ColorGradePreset =
  | "kodak-2383"
  | "fuji-eterna"
  | "teal-orange"
  | "leica-noir"
  | "nordic-cool";

const GRADE_MATRICES: Record<ColorGradePreset, string> = {
  "kodak-2383": "1.08 -0.03 0.00 0 0.01  0.00 1.03 0.00 0 0.00  -0.02 0.02 0.94 0 0.02  0 0 0 1 0",
  "fuji-eterna": "0.97 0.03 0.00 0 0.01  0.01 1.01 0.02 0 0.01  0.00 0.04 0.98 0 0.02  0 0 0 1 0",
  "teal-orange": "1.12 -0.05 -0.04 0 0.01  0.00 1.01 0.02 0 0.00  -0.06 0.07 1.06 0 0.02  0 0 0 1 0",
  "leica-noir": "0.33 0.56 0.11 0 -0.02  0.33 0.56 0.11 0 -0.02  0.33 0.56 0.11 0 -0.02  0 0 0 1 0",
  "nordic-cool": "0.94 0.00 0.02 0 0.00  0.00 0.99 0.03 0 0.00  0.02 0.04 1.08 0 0.01  0 0 0 1 0",
};

export interface ColorGradeLayerProps {
  preset?: ColorGradePreset;
  children: React.ReactNode;
}

/** R206｜电影级调色预设组件（<ColorGradeLayer>） */
export const ColorGradeLayer: React.FC<ColorGradeLayerProps> = ({
  preset = "kodak-2383",
  children,
}) => {
  const filterId = `grade-${useId().replace(/:/g, "")}`;
  return (
    <AbsoluteFill>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <defs>
          <filter id={filterId}>
            <feColorMatrix type="matrix" values={GRADE_MATRICES[preset]} />
          </filter>
        </defs>
      </svg>
      <AbsoluteFill style={{ filter: `url(#${filterId})` }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
