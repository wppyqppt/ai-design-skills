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

export interface LuxuryHorologyFilmAct {
  label: string;
  headline: string;
  sub: string;
}

export interface LuxuryHorologyFilmProps extends BaseFilmProps {
  hookHeadline: string;
  acts: LuxuryHorologyFilmAct[];
  kpis: KpiMetric[];
  benchmarkBars: Array<{ label: string; score: number }>;
}

export const defaultLuxuryHorologyFilmProps: LuxuryHorologyFilmProps = {
  "brand": {
    "brandName": "MAISON VALMONT",
    "tagline": "Calibre MV-09 · Genève Haute Horlogerie",
    "website": "maisonvalmont.ch",
    "accentColor": "#D4AF37",
    "secondaryColor": "#CBD5E1",
    "ctaText": ""
  },
  "variant": "16:9",
  "hookHeadline": "TIME, SCULPTED IN PLATINUM",
  "acts": [
    {
      "label": "I · SILENCE",
      "headline": "3% 极慢推进 · 冷银单束扫光",
      "sub": "950 铂金表壳与手工倒角桥板"
    },
    {
      "label": "II · CALIBRE MV-09",
      "headline": "312 枚手工打磨机芯零件",
      "sub": "72 小时动力储存 · 21,600 vph"
    }
  ],
  "kpis": [
    {
      "label": "机芯零件",
      "value": 312,
      "suffix": "",
      "delta": "手工日内瓦纹"
    },
    {
      "label": "动力储存",
      "value": 72,
      "suffix": "h",
      "delta": "双发条盒"
    },
    {
      "label": "全球限量",
      "value": 50,
      "suffix": "枚",
      "delta": "独立编号"
    }
  ],
  "benchmarkBars": [
    {
      "label": "日误差精度",
      "score": 99
    },
    {
      "label": "手工打磨工时",
      "score": 94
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
        R129 · 高奢腕表 / 珠宝 30s 暗场微电影
      </div>
    </AbsoluteFill>
  );
};

const StoryAct: React.FC<{ act: LuxuryHorologyFilmAct; accent: string; textColor: string; mutedColor: string; dark: boolean }> = ({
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

/** R129｜高奢腕表 / 珠宝 30s 暗场微电影（<LuxuryHorologyFilm>） */
export const LuxuryHorologyFilm: React.FC<LuxuryHorologyFilmProps> = (props) => {
  const { brand, hookHeadline, acts, kpis, benchmarkBars, showDebugHud = false } = props;
  const pal = PALETTES.luxuryDark;
  const accent = brand.accentColor || pal.accent;
  const { durationInFrames } = useVideoConfig();
  const totalActs = acts.length + 3;
  const segFrames = Math.max(60, Math.floor(durationInFrames / totalActs));

  return (
    <ColorGradeLayer preset="leica-noir">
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
        {showDebugHud ? <DebugTimelineHUD sceneName="R129-LuxuryHorologyFilm" /> : null}
      </AbsoluteFill>
    </ColorGradeLayer>
  );
};
