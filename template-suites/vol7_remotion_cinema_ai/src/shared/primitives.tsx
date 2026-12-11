import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_STACKS, SPRING_PRESETS } from "./tokens";
import { formatMetricValue } from "./motion";
import type { KpiMetric } from "./types";

export const AmbientGlowBackdrop: React.FC<{
  bg: string;
  accent: string;
  secondary?: string;
  intensity?: number;
}> = ({ bg, accent, secondary = "#6366F1", intensity = 0.28 }) => {
  const frame = useCurrentFrame();
  const driftX = Math.sin(frame * 0.018) * 6;
  const driftY = Math.cos(frame * 0.014) * 5;
  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          inset: "-15%",
          background: `radial-gradient(circle at ${28 + driftX}% ${24 + driftY}%, ${accent}${Math.round(intensity * 255).toString(16).padStart(2, "0")} 0%, transparent 52%), radial-gradient(circle at ${76 - driftX}% ${78 - driftY}%, ${secondary}${Math.round(intensity * 0.75 * 255).toString(16).padStart(2, "0")} 0%, transparent 55%)`,
          filter: "blur(48px)",
        }}
      />
    </AbsoluteFill>
  );
};

export const GlassCard: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
  dark?: boolean;
}> = ({ children, style, dark = true }) => (
  <div
    style={{
      background: dark ? "rgba(15, 23, 42, 0.62)" : "rgba(255, 255, 255, 0.82)",
      border: dark ? "1px solid rgba(255,255,255,0.14)" : "1px solid rgba(15,23,42,0.10)",
      backdropFilter: "blur(18px)",
      borderRadius: 20,
      padding: 28,
      boxShadow: dark
        ? "0 20px 50px rgba(0, 0, 0, 0.35)"
        : "0 18px 42px rgba(15, 23, 42, 0.08)",
      ...style,
    }}
  >
    {children}
  </div>
);

export const AnimatedKpiTile: React.FC<{
  metric: KpiMetric;
  delayFrames?: number;
  accent: string;
  textColor?: string;
  mutedColor?: string;
  dark?: boolean;
}> = ({
  metric,
  delayFrames = 0,
  accent,
  textColor = "#F8FAFC",
  mutedColor = "#94A3B8",
  dark = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({
    frame: Math.max(0, frame - delayFrames),
    fps,
    config: SPRING_PRESETS.snappy,
  });
  const countProgress = interpolate(frame, [delayFrames, delayFrames + 26], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const currentVal = metric.value * countProgress;
  const formatted = formatMetricValue(
    currentVal,
    metric.decimals ?? 0,
    metric.prefix ?? "",
    metric.suffix ?? metric.unit ?? "",
  );

  return (
    <GlassCard
      dark={dark}
      style={{
        transform: `translateY(${(1 - enter) * 28}px) scale(${0.94 + enter * 0.06})`,
        opacity: enter,
        display: "flex",
        flexDirection: "column",
        gap: 10,
      }}
    >
      <span
        style={{
          fontFamily: FONT_STACKS.sans,
          fontSize: 20,
          letterSpacing: "0.06em",
          textTransform: "uppercase",
          color: mutedColor,
          fontWeight: 600,
        }}
      >
        {metric.label}
      </span>
      <span
        style={{
          fontFamily: FONT_STACKS.mono,
          fontSize: 56,
          fontWeight: 700,
          color: textColor,
          lineHeight: 1.05,
        }}
      >
        {formatted}
      </span>
      {metric.delta ? (
        <span
          style={{
            fontFamily: FONT_STACKS.sans,
            fontSize: 20,
            color: accent,
            fontWeight: 600,
          }}
        >
          {metric.delta}
        </span>
      ) : null}
    </GlassCard>
  );
};

export const BrandEndCard: React.FC<{
  brandName: string;
  tagline?: string;
  ctaText?: string;
  website?: string;
  accent: string;
  bg?: string;
  textColor?: string;
}> = ({
  brandName,
  tagline,
  ctaText,
  website,
  accent,
  bg = "#05070D",
  textColor = "#F8FAFC",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: SPRING_PRESETS.cinematic });
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        justifyContent: "center",
        alignItems: "center",
        flexDirection: "column",
        gap: 24,
        padding: 80,
      }}
    >
      <div
        style={{
          width: 72,
          height: 4,
          borderRadius: 999,
          backgroundColor: accent,
          transform: `scaleX(${s})`,
        }}
      />
      <div
        style={{
          fontFamily: FONT_STACKS.sans,
          fontSize: 76,
          fontWeight: 800,
          color: textColor,
          letterSpacing: "-0.03em",
          opacity: s,
          transform: `translateY(${(1 - s) * 20}px)`,
          textAlign: "center",
        }}
      >
        {brandName}
      </div>
      {tagline ? (
        <div
          style={{
            fontFamily: FONT_STACKS.sans,
            fontSize: 30,
            color: textColor,
            opacity: s * 0.76,
            textAlign: "center",
            maxWidth: 920,
          }}
        >
          {tagline}
        </div>
      ) : null}
      {ctaText ? (
        <div
          style={{
            marginTop: 12,
            padding: "18px 42px",
            borderRadius: 999,
            backgroundColor: accent,
            color: "#05070D",
            fontFamily: FONT_STACKS.sans,
            fontSize: 26,
            fontWeight: 700,
            opacity: s,
            transform: `scale(${0.92 + s * 0.08})`,
          }}
        >
          {ctaText}
        </div>
      ) : null}
      {website ? (
        <div
          style={{
            fontFamily: FONT_STACKS.mono,
            fontSize: 22,
            color: textColor,
            opacity: s * 0.55,
            marginTop: 8,
          }}
        >
          {website}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
