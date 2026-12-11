/**
 * R106 | <AudioSpectrum> 四形态确定性音频频谱组件 (bars, wave, radial, led)
 */
import React from 'react';
import { z } from 'zod';
import { useAudioBeatSync } from '../../core/audioBeatSync';
import { useBrand } from '../../core/brandTokens';

export const AudioSpectrumSchema = z.object({
  variant: z.enum(['bars', 'wave', 'radial', 'led']).default('bars'),
  audioSrc: z.string().optional(),
  bpm: z.number().default(118),
  barCount: z.number().int().min(8).max(64).default(32),
  width: z.number().default(640),
  height: z.number().default(160),
});

export const AudioSpectrum: React.FC<z.infer<typeof AudioSpectrumSchema>> = ({
  variant = 'bars',
  audioSrc,
  bpm = 118,
  barCount = 32,
  width = 640,
  height = 160,
}) => {
  const brand = useBrand();
  const { spectrum } = useAudioBeatSync({ audioSrc, bpm, numberOfSamples: barCount });

  if (variant === 'radial') {
    const r0 = Math.min(width, height) * 0.28;
    const cx = width / 2;
    const cy = height / 2;
    return (
      <svg width={width} height={height}>
        {spectrum.map((v, i) => {
          const ang = (i / spectrum.length) * Math.PI * 2;
          const r1 = r0 + v * r0 * 0.9;
          return (
            <line
              key={i}
              x1={cx + Math.cos(ang) * r0}
              y1={cy + Math.sin(ang) * r0}
              x2={cx + Math.cos(ang) * r1}
              y2={cy + Math.sin(ang) * r1}
              stroke={brand.colors.accent}
              strokeWidth={4}
              strokeLinecap="round"
            />
          );
        })}
      </svg>
    );
  }

  if (variant === 'wave') {
    const pts = spectrum
      .map((v, i) => `${((i / (spectrum.length - 1)) * width).toFixed(1)},${(height - v * height * 0.85 - 10).toFixed(1)}`)
      .join(' ');
    return (
      <svg width={width} height={height}>
        <polyline points={pts} fill="none" stroke={brand.colors.accent} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    );
  }

  const gap = 6;
  const barW = Math.max(4, (width - gap * (spectrum.length - 1)) / spectrum.length);

  return (
    <svg width={width} height={height}>
      {spectrum.map((v, i) => {
        const h = Math.max(8, v * height * 0.92);
        const x = i * (barW + gap);
        const y = height - h;
        if (variant === 'led') {
          const segs = Math.max(1, Math.round(v * 10));
          return Array.from({ length: segs }, (_, s) => (
            <rect
              key={`${i}-${s}`}
              x={x}
              y={height - (s + 1) * (height / 10) + 2}
              width={barW}
              height={height / 10 - 4}
              rx={2}
              fill={s > 7 ? brand.colors.negative : s > 4 ? '#F59E0B' : brand.colors.positive}
            />
          ));
        }
        return <rect key={i} x={x} y={y} width={barW} height={h} rx={barW / 2} fill={brand.colors.accent} />;
      })}
    </svg>
  );
};
