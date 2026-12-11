import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";

export interface FormulaTerm {
  symbol: string;
  highlight?: boolean;
}

export interface MathFormulaRevealProps {
  terms: FormulaTerm[];
  caption?: string;
  staggerFrames?: number;
  accentColor?: string;
}

/** R202｜<MathFormulaReveal> 科学公式与推导逐项显现组件 */
export const MathFormulaReveal: React.FC<MathFormulaRevealProps> = ({
  terms,
  caption,
  staggerFrames = 12,
  accentColor = "#22D3EE",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
      <div style={{ display: "flex", alignItems: "baseline", gap: 14, fontFamily: FONT_STACKS.serif, fontSize: 64, color: "#F8FAFC" }}>
        {terms.map((term, i) => {
          const s = spring({ frame: Math.max(0, frame - i * staggerFrames), fps, config: SPRING_PRESETS.snappy });
          return (
            <span
              key={`${term.symbol}-${i}`}
              style={{
                opacity: s,
                transform: `translateY(${(1 - s) * 18}px)`,
                color: term.highlight ? accentColor : "#F8FAFC",
                fontStyle: /^[a-zA-Z]$/.test(term.symbol) ? "italic" : "normal",
              }}
            >
              {term.symbol}
            </span>
          );
        })}
      </div>
      {caption ? (
        <div style={{ fontFamily: FONT_STACKS.sans, fontSize: 20, color: "#94A3B8" }}>{caption}</div>
      ) : null}
    </div>
  );
};
