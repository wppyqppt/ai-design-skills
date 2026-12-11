/**
 * R56 | 逐词弹性拆词快剪 (<KineticWordSlam>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const KineticWordSlamSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  words: z.array(z.string()).default(['CODE', 'DRIVES', 'CINEMA', 'MOTION']),
  framesPerWord: z.number().int().default(24),
});

const Inner: React.FC<z.infer<typeof KineticWordSlamSchema>> = ({ words, framesPerWord }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const idx = Math.min(words.length - 1, Math.floor(frame / framesPerWord));
  const local = frame - idx * framesPerWord;
  const p = usePresetSpring(local, 0, 'nikePunchy');

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ fontSize: 136, fontWeight: 900, color: idx % 2 === 1 ? brand.colors.accent : brand.colors.textPrimary, transform: `scale(${0.75 + p * 0.33})` }}>
        {words[idx]}
      </div>
    </AbsoluteFill>
  );
};

export const KineticWordSlam: React.FC<z.infer<typeof KineticWordSlamSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
