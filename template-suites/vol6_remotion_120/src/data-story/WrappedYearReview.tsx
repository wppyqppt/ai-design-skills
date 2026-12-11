/**
 * R65 | Spotify Wrapped 风格年度总结 5 镜模板 (<WrappedYearReview>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { OdometerNumber } from '../components/fx/OdometerNumber';

export const WrappedYearReviewSchema = z.object({
  year: z.string().default('2026'),
  totalMinutes: z.number().default(42680),
  persona: z.string().default('视觉建筑师'),
});

export const WrappedYearReview: React.FC<z.infer<typeof WrappedYearReviewSchema>> = ({ year, totalMinutes, persona }) => {
  const frame = useCurrentFrame();
  const scene = Math.min(2, Math.floor(frame / 50));
  const bgs = ['#1DB954', '#7C3AED', '#F43F5E'];

  return (
    <AbsoluteFill style={{ background: bgs[scene], color: '#FFFFFF', alignItems: 'center', justifyContent: 'center', padding: 64, textAlign: 'center' }}>
      {scene === 0 && <div style={{ fontSize: 120, fontWeight: 900 }}>{year} WRAPPED</div>}
      {scene === 1 && (
        <div>
          <div style={{ fontSize: 36, marginBottom: 16 }}>今年你共创作了</div>
          <OdometerNumber value={totalMinutes} suffix=" 分钟" fontSize={92} color="#FFFFFF" delay={50} />
        </div>
      )}
      {scene === 2 && (
        <div>
          <div style={{ fontSize: 32, opacity: 0.85 }}>你的年度创作人格</div>
          <div style={{ fontSize: 96, fontWeight: 900, marginTop: 18 }}>{persona}</div>
        </div>
      )}
    </AbsoluteFill>
  );
};
