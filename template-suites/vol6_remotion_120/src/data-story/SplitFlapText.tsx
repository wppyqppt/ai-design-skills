/**
 * R60 | 3D 机械机场翻板文字 (<SplitFlapText>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

const CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-';

export const SplitFlapTextSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  targetText: z.string().default('LAUNCH 2026'),
});

const Inner: React.FC<z.infer<typeof SplitFlapTextSchema>> = ({ targetText }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ display: 'flex', gap: 12 }}>
        {targetText.split('').map((ch, i) => {
          const lockFrame = 18 + i * 5;
          const display = frame >= lockFrame || ch === ' ' ? ch : CHARS[(frame * 3 + i * 7) % CHARS.length];
          return (
            <div
              key={i}
              style={{
                width: 78,
                height: 112,
                borderRadius: 10,
                background: '#161B22',
                border: `1px solid ${brand.colors.border}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: brand.typography.mono,
                fontSize: 64,
                fontWeight: 800,
                color: '#FFFFFF',
                boxShadow: 'inset 0 -2px 0 rgba(0,0,0,0.6)',
              }}
            >
              {display}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SplitFlapText: React.FC<z.infer<typeof SplitFlapTextSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
