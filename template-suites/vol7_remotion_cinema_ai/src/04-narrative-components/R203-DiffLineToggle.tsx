import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface DiffLine {
  type: "context" | "remove" | "add";
  code: string;
}

export interface DiffLineToggleProps {
  filename: string;
  lines: DiffLine[];
}

/** R203｜<DiffLineToggle> 代码 Diff 红绿逐行演变组件 */
export const DiffLineToggle: React.FC<DiffLineToggleProps> = ({ filename, lines }) => {
  const frame = useCurrentFrame();
  let lineNo = 1;

  return (
    <div
      style={{
        width: 920,
        background: "#0B1120",
        borderRadius: 16,
        border: "1px solid rgba(148,163,184,0.22)",
        overflow: "hidden",
        fontFamily: FONT_STACKS.mono,
      }}
    >
      <div style={{ padding: "12px 20px", background: "#1E293B", color: "#94A3B8", fontSize: 15 }}>{filename}</div>
      <div style={{ padding: "12px 0" }}>
        {lines.map((line, i) => {
          const opacity = interpolate(frame, [i * 5, i * 5 + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          const bg =
            line.type === "remove"
              ? "rgba(239, 68, 68, 0.18)"
              : line.type === "add"
                ? "rgba(16, 185, 129, 0.18)"
                : "transparent";
          const prefix = line.type === "remove" ? "-" : line.type === "add" ? "+" : " ";
          const num = line.type === "remove" ? "  " : String(lineNo++).padStart(2, " ");
          return (
            <div
              key={i}
              style={{
                display: "flex",
                gap: 18,
                padding: "6px 20px",
                background: bg,
                opacity,
                fontSize: 18,
                color: line.type === "remove" ? "#FCA5A5" : line.type === "add" ? "#6EE7B7" : "#E2E8F0",
                textDecoration: line.type === "remove" ? "line-through" : "none",
              }}
            >
              <span style={{ color: "#64748B", userSelect: "none" }}>{num}</span>
              <span>{prefix}</span>
              <span>{line.code}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
