import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "../shared/tokens";

export interface SnapFeatureCard {
  title: string;
  subtitle: string;
}

export interface MagneticSnapGridProps {
  cards: SnapFeatureCard[];
  accentColor?: string;
}

/** R197｜<MagneticSnapGrid> 磁吸卡片自动归位拼图动画 */
export const MagneticSnapGrid: React.FC<MagneticSnapGridProps> = ({
  cards,
  accentColor = "#22D3EE",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 280px)", gap: 20 }}>
      {cards.map((card, i) => {
        const snap = spring({ frame: Math.max(0, frame - i * 3), fps, config: SPRING_PRESETS.snappy });
        const scatterX = Math.sin((i + 1) * 2.3) * 190 * (1 - snap);
        const scatterY = Math.cos((i + 1) * 1.9) * 140 * (1 - snap);
        const scatterRot = Math.sin((i + 1) * 3.1) * 18 * (1 - snap);
        return (
          <div
            key={card.title}
            style={{
              background: "rgba(15,23,42,0.8)",
              border: `1px solid ${snap > 0.9 ? accentColor : "rgba(255,255,255,0.14)"}`,
              borderRadius: 18,
              padding: 24,
              transform: `translate(${scatterX}px, ${scatterY}px) rotate(${scatterRot}deg)`,
              fontFamily: FONT_STACKS.sans,
            }}
          >
            <div style={{ fontSize: 22, fontWeight: 700, color: "#F8FAFC" }}>{card.title}</div>
            <div style={{ fontSize: 15, color: "#94A3B8", marginTop: 8 }}>{card.subtitle}</div>
          </div>
        );
      })}
    </div>
  );
};
