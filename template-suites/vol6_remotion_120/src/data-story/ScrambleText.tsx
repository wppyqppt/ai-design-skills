/**
 * R61 | 终端加密字符解码揭示 (<ScrambleText>)
 */
import React from 'react';
import { AbsoluteFill, random, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

const GLYPHS = '!@#$%^&*01ABCDEF<>?/';

export const ScrambleTextSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  text: z.string().default('SYSTEM ACCESS GRANTED'),
});

const Inner: React.FC<z.infer<typeof ScrambleTextSchema>> = ({ text }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const locked = Math.floor(frame / 3);
  const rendered = text
    .split('')
    .map((ch, i) => {
      if (ch === ' ' || i < locked) return ch;
      const idx = Math.floor(random(`scr-${frame}-${i}`) * GLYPHS.length);
      return GLYPHS[idx];
    })
    .join('');

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', background: '#05080F' }}>
      <div style={{ fontFamily: brand.typography.mono, fontSize: 60, fontWeight: 700, color: brand.colors.accentSecondary }}>
        &gt; {rendered}
        <span style={{ opacity: frame % 12 < 6 ? 1 : 0 }}>_</span>
      </div>
    </AbsoluteFill>
  );
};

export const ScrambleText: React.FC<z.infer<typeof ScrambleTextSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
