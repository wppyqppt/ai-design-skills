import React from "react";
import { useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface QRCodeScanCardProps {
  title?: string;
  subtitle?: string;
  accentColor?: string;
  size?: number;
}

/** Deterministic decorative 11x11 QR finder pattern for crisp vector preview */
const QR_GRID = [
  "11111010111",
  "10001001001",
  "10101011011",
  "10001000101",
  "11111010111",
  "00000011000",
  "10110100110",
  "01001110011",
  "11111011010",
  "10001001101",
  "11111010111",
];

/** R205｜<QRCodeScanCard> 带激光扫描光束的二维码引导卡 */
export const QRCodeScanCard: React.FC<QRCodeScanCardProps> = ({
  title = "扫码立即体验",
  subtitle = "Scan to Launch",
  accentColor = "#22D3EE",
  size = 220,
}) => {
  const frame = useCurrentFrame();
  const scanRatio = (Math.sin(frame * 0.12) + 1) / 2;
  const cell = size / QR_GRID.length;

  return (
    <div
      style={{
        background: "#FFFFFF",
        borderRadius: 24,
        padding: 28,
        display: "inline-flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 16,
        boxShadow: "0 24px 60px rgba(0,0,0,0.32)",
      }}
    >
      <div style={{ position: "relative", width: size, height: size }}>
        <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
          {QR_GRID.map((row, r) =>
            row.split("").map((bit, c) =>
              bit === "1" ? (
                <rect key={`${r}-${c}`} x={c * cell} y={r * cell} width={cell - 1} height={cell - 1} rx={2} fill="#0F172A" />
              ) : null,
            ),
          )}
        </svg>
        <div
          style={{
            position: "absolute",
            left: -8,
            right: -8,
            top: scanRatio * (size - 4),
            height: 4,
            background: accentColor,
            boxShadow: `0 0 18px 4px ${accentColor}`,
            borderRadius: 999,
          }}
        />
      </div>
      <div style={{ textAlign: "center", fontFamily: FONT_STACKS.sans }}>
        <div style={{ fontSize: 22, fontWeight: 800, color: "#0F172A" }}>{title}</div>
        <div style={{ fontSize: 15, color: "#64748B", marginTop: 4 }}>{subtitle}</div>
      </div>
    </div>
  );
};
