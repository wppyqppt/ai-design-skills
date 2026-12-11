import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { FONT_STACKS, PALETTES, SPRING_PRESETS } from "../shared/tokens";
import { AmbientGlowBackdrop, AnimatedKpiTile, BrandEndCard, GlassCard } from "../shared/primitives";
import { ColorGradeLayer } from "../05-grading-audio-delivery/R206-ColorGradeLayer";
import { AdaptiveFilmFinish } from "../05-grading-audio-delivery/R210-AdaptiveFilmFinish";
import { DebugTimelineHUD } from "../05-grading-audio-delivery/R214-DebugTimelineHUD";
import type { BaseFilmProps, KpiMetric } from "../shared/types";

export interface SportKineticAdAct {
  label: string;
  headline: string;
  sub: string;
}

export interface SportKineticAdProps extends BaseFilmProps {
  hookHeadline: string;
  acts: SportKineticAdAct[];
  kpis: KpiMetric[];
  benchmarkBars: Array<{ label: string; score: number }>;
}

export const defaultSportKineticAdProps: SportKineticAdProps = {
  "brand": {
    "brandName": "AERO CARBON X",
    "tagline": "全掌铲形碳板 · 能量回馈 89%",
    "website": "aerorun.co/drop",
    "accentColor": "#CCFF00",
    "secondaryColor": "#FF3B30",
    "ctaText": "12 月 18 日 10:00 限量抽签"
  },
  "variant": "9:16",
  "hookHeadline": "128 BPM · BREAK YOUR PERSONAL BEST",
  "acts": [
    {
      "label": "01 · KINETIC SPLIT",
      "headline": "182g 超轻 · 全掌碳板 · 临界发泡",
      "sub": "128 BPM 强鼓点拆词冲击"
    },
    {
      "label": "02 · COLORWAY DROP",
      "headline": "霓虹荧光 / 暗夜黑曜 / 极光银限量发售",
      "sub": "SNKRS 级能量张力与精准留白"
    }
  ],
  "kpis": [
    {
      "label": "单只重量",
      "value": 182,
      "suffix": "g",
      "delta": "US 9 实测"
    },
    {
      "label": "能量回馈",
      "value": 89,
      "suffix": "%",
      "delta": "PEBA 超临界"
    },
    {
      "label": "配速提升",
      "value": 4.2,
      "decimals": 1,
      "suffix": "%",
      "delta": "马拉松实测"
    }
  ],
  "benchmarkBars": [
    {
      "label": "AERO CARBON X 回弹",
      "score": 89
    },
    {
      "label": "常规 EVA 中底",
      "score": 54
    }
  ]
};

const HookAct: React.FC<{ hookHeadline: string; brandName: string; accent: string; textColor: string; mutedColor: string }> = ({
  hookHeadline,
  brandName,
  accent,
  textColor,
  mutedColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: SPRING_PRESETS.snappy });
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 88, textAlign: "center" }}>
      <div style={{ fontFamily: FONT_STACKS.mono, fontSize: 22, letterSpacing: "0.22em", color: accent, marginBottom: 24, opacity: pop }}>
        {brandName}
      </div>
      <div
        style={{
          fontFamily: FONT_STACKS.sans,
          fontSize: 78,
          fontWeight: 900,
          lineHeight: 1.12,
          color: textColor,
          maxWidth: 1280,
          transform: `translateY(${(1 - pop) * 32}px) scale(${0.96 + pop * 0.04})`,
          opacity: pop,
        }}
      >
        {hookHeadline}
      </div>
      <div style={{ marginTop: 28, width: 120, height: 4, borderRadius: 999, backgroundColor: accent, opacity: pop }} />
      <div style={{ marginTop: 20, fontFamily: FONT_STACKS.mono, fontSize: 18, color: mutedColor, opacity: pop * 0.85 }}>
        R134 · 潮流运动 / 跑鞋科技 20s 高能短片
      </div>
    </AbsoluteFill>
  );
};

const StoryAct: React.FC<{ act: SportKineticAdAct; accent: string; textColor: string; mutedColor: string; dark: boolean }> = ({
  act,
  accent,
  textColor,
  mutedColor,
  dark,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: SPRING_PRESETS.cinematic });
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 88 }}>
      <GlassCard
        dark={dark}
        style={{
          width: "100%",
          maxWidth: 1180,
          padding: 56,
          transform: `translateY(${(1 - enter) * 28}px)`,
          opacity: enter,
        }}
      >
        <div style={{ fontFamily: FONT_STACKS.mono, fontSize: 20, color: accent, letterSpacing: "0.14em", fontWeight: 700 }}>
          {act.label}
        </div>
        <div style={{ fontFamily: FONT_STACKS.sans, fontSize: 56, fontWeight: 800, color: textColor, marginTop: 18, lineHeight: 1.2 }}>
          {act.headline}
        </div>
        <div style={{ fontFamily: FONT_STACKS.sans, fontSize: 28, color: mutedColor, marginTop: 20, lineHeight: 1.5 }}>
          {act.sub}
        </div>
      </GlassCard>
    </AbsoluteFill>
  );
};

const MetricsAndBarsAct: React.FC<{
  kpis: KpiMetric[];
  bars: Array<{ label: string; score: number }>;
  accent: string;
  textColor: string;
  mutedColor: string;
  dark: boolean;
}> = ({ kpis, bars, accent, textColor, mutedColor, dark }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 72, gap: 36 }}>
      <div style={{ display: "grid", gridTemplateColumns: `repeat(${Math.min(3, kpis.length)}, minmax(0, 1fr))`, gap: 24, width: "100%", maxWidth: 1260 }}>
        {kpis.map((m, idx) => (
          <AnimatedKpiTile
            key={m.label}
            metric={m}
            delayFrames={idx * 8}
            accent={accent}
            textColor={textColor}
            mutedColor={mutedColor}
            dark={dark}
          />
        ))}
      </div>
      <GlassCard dark={dark} style={{ width: "100%", maxWidth: 1260, padding: 36, display: "flex", flexDirection: "column", gap: 18 }}>
        {bars.map((bar, idx) => {
          const grow = interpolate(frame, [10 + idx * 6, 42 + idx * 6], [0, bar.score], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          return (
            <div key={bar.label} style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontFamily: FONT_STACKS.sans, fontSize: 20, color: textColor, fontWeight: 600 }}>
                <span>{bar.label}</span>
                <span style={{ fontFamily: FONT_STACKS.mono, color: accent }}>{grow.toFixed(1)}</span>
              </div>
              <div style={{ height: 14, borderRadius: 999, background: "rgba(148,163,184,0.22)", overflow: "hidden" }}>
                <div style={{ width: `${Math.min(100, grow)}%`, height: "100%", borderRadius: 999, background: accent }} />
              </div>
            </div>
          );
        })}
      </GlassCard>
    </AbsoluteFill>
  );
};

/** R134｜潮流运动 / 跑鞋科技 20s 高能短片（<SportKineticAd>） */
export const SportKineticAd: React.FC<SportKineticAdProps> = (props) => {
  const { brand, hookHeadline, acts, kpis, benchmarkBars, showDebugHud = false } = props;
  const pal = PALETTES.sportKinetic;
  const accent = brand.accentColor || pal.accent;
  const { durationInFrames } = useVideoConfig();
  const totalActs = acts.length + 3;
  const segFrames = Math.max(60, Math.floor(durationInFrames / totalActs));

  return (
    <ColorGradeLayer preset="teal-orange">
      <AbsoluteFill>
        <AmbientGlowBackdrop bg={brand.backgroundColor || pal.bg} accent={accent} secondary={brand.secondaryColor || pal.accentAlt} />
        <TransitionSeries>
          <TransitionSeries.Sequence durationInFrames={segFrames}>
            <HookAct
              hookHeadline={hookHeadline}
              brandName={brand.brandName}
              accent={accent}
              textColor={pal.text}
              mutedColor={pal.muted}
            />
          </TransitionSeries.Sequence>
          <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 12 })} />
          {acts.map((act, idx) => (
            <React.Fragment key={act.label}>
              <TransitionSeries.Sequence durationInFrames={segFrames}>
                <StoryAct act={act} accent={accent} textColor={pal.text} mutedColor={pal.muted} dark={true} />
              </TransitionSeries.Sequence>
              <TransitionSeries.Transition
                presentation={idx % 2 === 0 ? slide({ direction: "from-right" }) : fade()}
                timing={linearTiming({ durationInFrames: 12 })}
              />
            </React.Fragment>
          ))}
          <TransitionSeries.Sequence durationInFrames={segFrames + 24}>
            <MetricsAndBarsAct
              kpis={kpis}
              bars={benchmarkBars}
              accent={accent}
              textColor={pal.text}
              mutedColor={pal.muted}
              dark={true}
            />
          </TransitionSeries.Sequence>
          <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 14 })} />
          <TransitionSeries.Sequence durationInFrames={segFrames + 18}>
            <BrandEndCard
              brandName={brand.brandName}
              tagline={brand.tagline}
              ctaText={brand.ctaText}
              website={brand.website}
              accent={accent}
              bg={brand.backgroundColor || pal.bg}
              textColor={pal.text}
            />
          </TransitionSeries.Sequence>
        </TransitionSeries>
        <AdaptiveFilmFinish theme="dark" />
        {showDebugHud ? <DebugTimelineHUD sceneName="R134-SportKineticAd" /> : null}
      </AbsoluteFill>
    </ColorGradeLayer>
  );
};
