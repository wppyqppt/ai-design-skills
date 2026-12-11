/**
 * R11 | <TransitionSeries> 扫光与 Luma Matte 遮罩转场库
 * Custom @remotion/transitions presentations for 12 trans_* light sweeps & 8 matte_wipe_* luma mattes.
 */
import React from 'react';
import type { TransitionPresentation, TransitionPresentationComponentProps } from '@remotion/transitions';
import { AbsoluteFill } from 'remotion';

export type LightSweepPreset =
  | 'trans_01_gold_flare' | 'trans_02_cyan_beam' | 'trans_03_prism_sweep'
  | 'trans_04_warm_leak' | 'trans_05_silver_slash' | 'trans_06_ink_bloom'
  | 'trans_07_radial_glow' | 'trans_08_bokeh_wash' | 'trans_09_neon_wipe'
  | 'trans_10_soft_flash' | 'trans_11_spark_trail' | 'trans_12_horizon_glow';

export type LumaMattePreset =
  | 'matte_wipe_01_diagonal' | 'matte_wipe_02_iris' | 'matte_wipe_03_blinds'
  | 'matte_wipe_04_brush' | 'matte_wipe_05_split' | 'matte_wipe_06_clock'
  | 'matte_wipe_07_ink' | 'matte_wipe_08_bauhaus';

const LightSweepComponent: React.FC<
  TransitionPresentationComponentProps<{ preset: LightSweepPreset; accentColor: string }>
> = ({ children, presentationDirection, presentationProgress, passedProps }) => {
  const isEntering = presentationDirection === 'entering';
  const opacity = isEntering
    ? Math.max(0, Math.min(1, (presentationProgress - 0.35) / 0.35))
    : Math.max(0, Math.min(1, 1 - presentationProgress / 0.65));
  const flarePeak = Math.sin(presentationProgress * Math.PI);
  const sweepX = (presentationProgress - 0.5) * 180;

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>
      {isEntering && (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            mixBlendMode: 'screen',
            opacity: flarePeak * 0.9,
            background: `linear-gradient(115deg, transparent ${40 + sweepX * 0.4}%, ${passedProps.accentColor} ${50 + sweepX * 0.4}%, transparent ${62 + sweepX * 0.4}%)`,
          }}
        />
      )}
    </AbsoluteFill>
  );
};

export function lightSweepTransition(
  preset: LightSweepPreset = 'trans_02_cyan_beam',
  accentColor = '#60A5FA'
): TransitionPresentation<{ preset: LightSweepPreset; accentColor: string }> {
  return {
    component: LightSweepComponent,
    props: { preset, accentColor },
  };
}

const LumaMatteComponent: React.FC<
  TransitionPresentationComponentProps<{ preset: LumaMattePreset }>
> = ({ children, presentationDirection, presentationProgress, passedProps }) => {
  const isEntering = presentationDirection === 'entering';
  const pct = Math.round(presentationProgress * 100);
  const clipPath =
    passedProps.preset === 'matte_wipe_02_iris'
      ? `circle(${Math.round(presentationProgress * 150)}% at 50% 50%)`
      : passedProps.preset === 'matte_wipe_05_split'
      ? `inset(0 ${Math.round((1 - presentationProgress) * 50)}% 0 ${Math.round((1 - presentationProgress) * 50)}%)`
      : `polygon(0 0, ${pct + 15}% 0, ${Math.max(0, pct - 15)}% 100%, 0 100%)`;

  return (
    <AbsoluteFill style={{ clipPath: isEntering ? clipPath : undefined }}>
      {children}
    </AbsoluteFill>
  );
};

export function lumaMatteTransition(
  preset: LumaMattePreset = 'matte_wipe_01_diagonal'
): TransitionPresentation<{ preset: LumaMattePreset }> {
  return {
    component: LumaMatteComponent,
    props: { preset },
  };
}
