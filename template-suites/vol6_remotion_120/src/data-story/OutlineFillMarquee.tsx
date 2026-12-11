/**
 * R59 | 空心描边字与实心字反向横移 (<OutlineFillMarquee>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const OutlineFillMarqueeSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  focusWord: z.string().default('CREATIVE'),
});

const Inner: React.FC<z.infer<typeof OutlineFillMarqueeSchema>> = ({ focusWord }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const filled = frame >= 36;
  const shift = frame * 4;

  return (
    <AbsoluteFill style={{ justifyContent: 'center', gap: 18, overflow: 'hidden' }}>
      {[1, -1, 1].map((dir, row) => (
        <div
          key={row}
          style={{
            whiteSpace: 'nowrap',
            fontSize: 112,
            fontWeight: 900,
            transform: `translateX(${dir * (shift - 200)}px)`,
            color: row === 1 && filled ? brand.colors.accent : 'transparent',
            WebkitTextStroke: `2px ${row === 1 ? brand.colors.accent : brand.colors.textSecondary}`,
          }}
        >
          {Array.from({ length: 6 }, () => focusWord).join(' · ')}
        </div>
      ))}
    </AbsoluteFill>
  );
};

export const OutlineFillMarquee: React.FC<z.infer<typeof OutlineFillMarqueeSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
