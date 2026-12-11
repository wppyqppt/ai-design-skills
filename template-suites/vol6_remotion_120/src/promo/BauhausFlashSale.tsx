/**
 * R53 | 大促 / 周年庆高能几何撞色闪切片 (<BauhausFlashSale>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { useAudioBeatSync } from '../core/audioBeatSync';

export const BauhausFlashSaleSchema = z.object({
  headline: z.string().default('ANNUAL SALE'),
  discount: z.string().default('50% OFF'),
  bpm: z.number().default(128),
});

export const BauhausFlashSale: React.FC<z.infer<typeof BauhausFlashSaleSchema>> = ({ headline, discount, bpm }) => {
  const frame = useCurrentFrame();
  const { beatIndex, beatPulse } = useAudioBeatSync({ bpm });
  const palettes = [
    { bg: '#E63946', fg: '#F1FAEE', accent: '#FFB703' },
    { bg: '#1D3557', fg: '#FFB703', accent: '#E63946' },
    { bg: '#FFB703', fg: '#111827', accent: '#E63946' },
  ];
  const pal = palettes[beatIndex % palettes.length];
  void frame;

  return (
    <AbsoluteFill style={{ backgroundColor: pal.bg, color: pal.fg, alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ position: 'absolute', left: 80, top: 80, width: 140, height: 140, borderRadius: 999, backgroundColor: pal.accent, transform: `scale(${1 + beatPulse * 0.15})` }} />
      <div style={{ textAlign: 'center', transform: `scale(${1 + beatPulse * 0.08})` }}>
        <div style={{ fontSize: 38, fontWeight: 900, letterSpacing: '0.2em' }}>{headline}</div>
        <div style={{ fontSize: 148, fontWeight: 900, lineHeight: 1.05 }}>{discount}</div>
      </div>
    </AbsoluteFill>
  );
};
