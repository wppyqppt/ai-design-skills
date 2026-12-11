/**
 * R64 | 独立报纸头条 12fps 定格快闪 (<NewspaperFlash>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { quantizeFrame } from '../core/motionPresets';
import { PrintTextureOverlay } from '../core/PrintTextureOverlay';

export const NewspaperFlashSchema = z.object({
  headlines: z.array(z.string()).default([
    'BREAKING: CODE BECOMES CINEMA',
    'DESIGN SYSTEMS ENTER VIDEO ERA',
    '120 TEMPLATES SHIPPED TODAY',
  ]),
});

export const NewspaperFlash: React.FC<z.infer<typeof NewspaperFlashSchema>> = ({ headlines }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const q = quantizeFrame(frame, fps, 12);
  const idx = frame < 48 ? Math.floor(q / 6) % headlines.length : headlines.length - 1;

  return (
    <AbsoluteFill style={{ background: '#ECE8DF', color: '#141414', alignItems: 'center', justifyContent: 'center', padding: 80 }}>
      <div style={{ borderTop: '6px solid #141414', borderBottom: '6px solid #141414', padding: '42px 24px', textAlign: 'center', width: '90%' }}>
        <div style={{ fontFamily: 'Georgia, serif', fontSize: 82, fontWeight: 900, lineHeight: 1.1 }}>
          <span style={{ background: frame >= 56 ? '#FDE047' : 'transparent', padding: '0 14px' }}>{headlines[idx]}</span>
        </div>
      </div>
      <PrintTextureOverlay kind="film-grain" opacity={0.22} />
    </AbsoluteFill>
  );
};
