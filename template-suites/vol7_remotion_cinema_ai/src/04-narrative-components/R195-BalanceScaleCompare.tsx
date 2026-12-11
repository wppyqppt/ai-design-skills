import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface BalanceScaleCompareProps {
  leftLabel: string;
  rightLabel: string;
  tiltDeg?: number;
  accentColor?: string;
}

/** R195｜<BalanceScaleCompare> 天平杠杆动态称重隐喻组件 */
export const BalanceScaleCompare: React.FC<BalanceScaleCompareProps> = ({
  leftLabel,
  rightLabel,
  tiltDeg = 14,
  accentColor = "#10B981",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const settle = spring({ frame, fps, config: { damping: 9, stiffness: 90, mass: 1.2 } });
  const currentTilt = settle * tiltDeg;

  return (
    <svg width={640} height={320} viewBox="0 0 640 320">
      <line x1={320} y1={280} x2={320} y2={90} stroke="#CBD5E1" strokeWidth={4} />
      <line x1={230} y1={280} x2={410} y2={280} stroke="#CBD5E1" strokeWidth={5} strokeLinecap="round" />
      <g transform={`rotate(${currentTilt} 320 110)`}>
        <line x1={120} y1={110} x2={520} y2={110} stroke="#F8FAFC" strokeWidth={5} strokeLinecap="round" />
        <rect x={92} y={76} width={56} height={34} rx={8} fill="#64748B" />
        <rect x={480} y={54} width={80} height={56} rx={10} fill={accentColor} />
        <text x={120} y={156} textAnchor="middle" fill="#94A3B8" fontSize={18} fontFamily={FONT_STACKS.sans}>{leftLabel}</text>
        <text x={520} y={156} textAnchor="middle" fill={accentColor} fontSize={20} fontWeight={700} fontFamily={FONT_STACKS.sans}>{rightLabel}</text>
      </g>
      <circle cx={320} cy={110} r={9} fill={accentColor} />
    </svg>
  );
};
