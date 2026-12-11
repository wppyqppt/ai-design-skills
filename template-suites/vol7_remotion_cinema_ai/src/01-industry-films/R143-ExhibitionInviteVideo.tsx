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

export interface ExhibitionInviteVideoAct {
  label: string;
  headline: string;
  sub: string;
}

export interface ExhibitionInviteVideoProps extends BaseFilmProps {
  hookHeadline: string;
  acts: ExhibitionInviteVideoAct[];
  kpis: KpiMetric[];
  benchmarkBars: Array<{ label: string; score: number }>;
}

export const defaultExhibitionInviteVideoProps: ExhibitionInviteVideoProps = {
  "brand": {
    "brandName": "光影之间 · BETWEEN LIGHT",
    "tagline": "2027.01.15 – 03.30 · 上海西岸当代艺术中心 B 馆",
    "website": "扫码预约开幕夜电子票根",
    "accentColor": "#1C1917",
    "secondaryColor": "#B45309",
    "ctaText": "诚邀莅临开幕预展"
  },
  "variant": "9:16",
  "hookHeadline": "INVITATION · 2027 冬季特展",
  "acts": [
    {
      "label": "01 · PAPER UNFOLD",
      "headline": "纸张折痕展开 · 策展大衬线显影",
      "sub": "3 件代表性光影装置画廊缓推"
    },
    {
      "label": "02 · DIGITAL TICKET",
      "headline": "2027.01.15 19:00 开幕酒会",
      "sub": "凭预约二维码入场"
    }
  ],
  "kpis": [
    {
      "label": "参展作品",
      "value": 46,
      "suffix": "件",
      "delta": "全球 12 位艺术家"
    },
    {
      "label": "展期天数",
      "value": 75,
      "suffix": "天",
      "delta": "周二至周日开放"
    }
  ],
  "benchmarkBars": [
    {
      "label": "开幕夜名额余量",
      "score": 28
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
        R143 · 艺术展 / 文化沙龙 20s 电子邀请函视频
      </div>
    </AbsoluteFill>
  );
};

const StoryAct: React.FC<{ act: ExhibitionInviteVideoAct; accent: string; textColor: string; mutedColor: string; dark: boolean }> = ({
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

/** R143｜艺术展 / 文化沙龙 20s 电子邀请函视频（<ExhibitionInviteVideo>） */
export const ExhibitionInviteVideo: React.FC<ExhibitionInviteVideoProps> = (props) => {
  const { brand, hookHeadline, acts, kpis, benchmarkBars, showDebugHud = false } = props;
  const pal = PALETTES.ramsWarm;
  const accent = brand.accentColor || pal.accent;
  const { durationInFrames } = useVideoConfig();
  const totalActs = acts.length + 3;
  const segFrames = Math.max(60, Math.floor(durationInFrames / totalActs));

  return (
    <ColorGradeLayer preset="fuji-eterna">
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
                <StoryAct act={act} accent={accent} textColor={pal.text} mutedColor={pal.muted} dark={false} />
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
              dark={false}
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
        <AdaptiveFilmFinish theme="light" />
        {showDebugHud ? <DebugTimelineHUD sceneName="R143-ExhibitionInviteVideo" /> : null}
      </AbsoluteFill>
    </ColorGradeLayer>
  );
};
