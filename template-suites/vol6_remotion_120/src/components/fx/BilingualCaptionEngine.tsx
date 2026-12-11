/**
 * R119 | <BilingualCaptionEngine> 双语 SRT 字幕样式引擎组件
 */
import React, { useMemo } from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { useBrand } from '../../core/brandTokens';

interface SrtEntry {
  startSec: number;
  endSec: number;
  primary: string;
  secondary: string;
}

function parseTime(ts: string): number {
  const [h, m, rest] = ts.trim().split(':');
  const [s, ms] = rest.replace(',', '.').split('.');
  return Number(h) * 3600 + Number(m) * 60 + Number(s) + Number(ms ?? 0) / 1000;
}

export function parseBilingualSrt(srt: string): SrtEntry[] {
  return srt
    .trim()
    .split(/\n\s*\n/)
    .map((block) => {
      const lines = block.split('\n').map((l) => l.trim()).filter(Boolean);
      const timeLine = lines.find((l) => l.includes('-->')) ?? '00:00:00,000 --> 00:00:03,000';
      const [a, b] = timeLine.split('-->');
      const idx = lines.indexOf(timeLine);
      return {
        startSec: parseTime(a),
        endSec: parseTime(b),
        primary: lines[idx + 1] ?? '',
        secondary: lines[idx + 2] ?? '',
      };
    });
}

export const BilingualCaptionEngine: React.FC<{
  srtText: string;
  skin?: 'cinema' | 'glass' | 'editorial' | 'minimal';
}> = ({ srtText, skin = 'glass' }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  const entries = useMemo(() => parseBilingualSrt(srtText), [srtText]);
  const t = frame / fps;
  const active = entries.find((e) => t >= e.startSec && t <= e.endSec);
  if (!active) return null;

  return (
    <div style={{ position: 'absolute', left: '8%', right: '8%', bottom: '8%', display: 'flex', justifyContent: 'center' }}>
      <div
        style={{
          padding: '14px 28px',
          borderRadius: skin === 'glass' ? 16 : 6,
          background: skin === 'cinema' ? 'transparent' : 'rgba(10,14,22,0.78)',
          borderLeft: skin === 'editorial' ? `5px solid ${brand.colors.accent}` : undefined,
          textAlign: 'center',
          maxWidth: '86%',
        }}
      >
        <div style={{ fontSize: 32, fontWeight: 700, color: '#FFFFFF', lineHeight: 1.3 }}>{active.primary}</div>
        {active.secondary && (
          <div style={{ fontSize: 20, color: 'rgba(255,255,255,0.8)', marginTop: 4 }}>{active.secondary}</div>
        )}
      </div>
    </div>
  );
};
