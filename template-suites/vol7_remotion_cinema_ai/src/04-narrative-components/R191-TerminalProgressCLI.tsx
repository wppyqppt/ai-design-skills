import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface TerminalProgressCLIProps {
  command: string;
  steps: string[];
  accentColor?: string;
}

const BRAILLE = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"];

/** R191｜<TerminalProgressCLI> 终端进度条与 ASCII Spinner 组件 */
export const TerminalProgressCLI: React.FC<TerminalProgressCLIProps> = ({
  command,
  steps,
  accentColor = "#22D3EE",
}) => {
  const frame = useCurrentFrame();
  const cmdTyped = Math.floor(interpolate(frame, [0, 22], [0, command.length], { extrapolateRight: "clamp" }));
  const progress = interpolate(frame, [24, 90], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const filledBlocks = Math.round(progress * 28);
  const bar = "█".repeat(filledBlocks) + "░".repeat(28 - filledBlocks);
  const spinner = BRAILLE[Math.floor(frame / 2) % BRAILLE.length];

  return (
    <div
      style={{
        width: 860,
        background: "#0B1120",
        border: "1px solid rgba(148,163,184,0.22)",
        borderRadius: 16,
        padding: 32,
        fontFamily: FONT_STACKS.mono,
        color: "#E2E8F0",
        fontSize: 19,
        lineHeight: 1.75,
      }}
    >
      <div>
        <span style={{ color: accentColor }}>$ </span>
        {command.slice(0, cmdTyped)}
      </div>
      {frame >= 24 ? (
        <>
          <div style={{ marginTop: 14, color: accentColor }}>
            {progress < 1 ? `${spinner} Building...` : "✓ Ready"} [{bar}] {Math.round(progress * 100)}%
          </div>
          <div style={{ marginTop: 14 }}>
            {steps.map((step, i) => {
              const threshold = (i + 1) / steps.length;
              if (progress < threshold - 0.15) return null;
              const done = progress >= threshold;
              return (
                <div key={step} style={{ color: done ? "#34D399" : "#94A3B8" }}>
                  {done ? "✓" : spinner} {step}
                </div>
              );
            })}
          </div>
        </>
      ) : null}
    </div>
  );
};
